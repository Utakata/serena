import glob
import json
import os
import shutil
import subprocess
import sys
from logging import Logger
from pathlib import Path
from typing import Any, Literal

import click
from sensai.util import logging
from sensai.util.logging import FileLoggerContext, datetime_tag
from tqdm import tqdm

from serena.agent import SerenaAgent
from serena.config.context_mode import SerenaAgentContext, SerenaAgentMode
from serena.config.serena_config import ProjectConfig, SerenaConfig, SerenaPaths
from serena.constants import (
    DEFAULT_CONTEXT,
    DEFAULT_MODES,
    PROMPT_TEMPLATES_DIR_IN_USER_HOME,
    PROMPT_TEMPLATES_DIR_INTERNAL,
    SERENA_LOG_FORMAT,
    SERENA_MANAGED_DIR_IN_HOME,
    SERENAS_OWN_CONTEXT_YAMLS_DIR,
    SERENAS_OWN_MODE_YAMLS_DIR,
    USER_CONTEXT_YAMLS_DIR,
    USER_MODE_YAMLS_DIR,
)
from serena.mcp import SerenaMCPFactory, SerenaMCPFactorySingleProcess
from serena.project import Project
from serena.tools import FindReferencingSymbolsTool, FindSymbolTool, GetSymbolsOverviewTool, SearchForPatternTool, ToolRegistry
from serena.util.logging import MemoryLogHandler
from solidlsp.ls_config import Language
from solidlsp.util.subprocess_util import subprocess_kwargs

log = logging.getLogger(__name__)

# --------------------- Utilities -------------------------------------


def _open_in_editor(path: str) -> None:
    """Open the given file in the system's default editor or viewer."""
    editor = os.environ.get("EDITOR")
    run_kwargs = subprocess_kwargs()
    try:
        if editor:
            subprocess.run([editor, path], check=False, **run_kwargs)
        elif sys.platform.startswith("win"):
            try:
                os.startfile(path)
            except OSError:
                subprocess.run(["notepad.exe", path], check=False, **run_kwargs)
        elif sys.platform == "darwin":
            subprocess.run(["open", path], check=False, **run_kwargs)
        else:
            subprocess.run(["xdg-open", path], check=False, **run_kwargs)
    except Exception as e:
        print(f"Failed to open {path}: {e}")


class ProjectType(click.ParamType):
    """ParamType allowing either a project name or a path to a project directory."""

    name = "[PROJECT_NAME|PROJECT_PATH]"

    def convert(self, value: str, param: Any, ctx: Any) -> str:
        path = Path(value).resolve()
        if path.exists() and path.is_dir():
            return str(path)
        return value


PROJECT_TYPE = ProjectType()


class AutoRegisteringGroup(click.Group):
    """
    A click.Group subclass that automatically registers any click.Command
    attributes defined on the class into the group.

    After initialization, it inspects its own class for attributes that are
    instances of click.Command (typically created via @click.command) and
    calls self.add_command(cmd) on each. This lets you define your commands
    as static methods on the subclass for IDE-friendly organization without
    manual registration.
    """

    def __init__(self, name: str, help: str):
        super().__init__(name=name, help=help)
        # Scan class attributes for click.Command instances and register them.
        for attr in dir(self.__class__):
            cmd = getattr(self.__class__, attr)
            if isinstance(cmd, click.Command):
                self.add_command(cmd)


class TopLevelCommands(AutoRegisteringGroup):
    """Serenaのコアコマンドを含むルートCLIグループ。"""

    def __init__(self) -> None:
        super().__init__(name="serena", help="Serena CLIコマンド。各コマンドの詳細については、`<command> --help`を実行してください。")

    @staticmethod
    @click.command("start-mcp-server", help="Serena MCPサーバーを起動します。")
    @click.option("--project", "project", type=PROJECT_TYPE, default=None, help="起動時にアクティブ化するプロジェクトのパスまたは名前。")
    @click.option("--project-file", "project", type=PROJECT_TYPE, default=None, help="[非推奨] 代わりに--projectを使用してください。")
    @click.argument("project_file_arg", type=PROJECT_TYPE, required=False, default=None, metavar="")
    @click.option(
        "--context", type=str, default=DEFAULT_CONTEXT, show_default=True, help="組み込みのコンテキスト名またはカスタムコンテキストYAMLへのパス。"
    )
    @click.option(
        "--mode",
        "modes",
        type=str,
        multiple=True,
        default=DEFAULT_MODES,
        show_default=True,
        help="組み込みのモード名またはカスタムモードYAMLへのパス。",
    )
    @click.option("--transport", type=click.Choice(["stdio", "sse"]), default="stdio", show_default=True, help="トランスポートプロトコル。")
    @click.option("--host", type=str, default="0.0.0.0", show_default=True)
    @click.option("--port", type=int, default=8000, show_default=True)
    @click.option("--enable-web-dashboard", type=bool, is_flag=False, default=None, help="設定ファイル内のダッシュボード設定を上書きします。")
    @click.option("--enable-gui-log-window", type=bool, is_flag=False, default=None, help="設定ファイル内のGUIログウィンドウ設定を上書きします。")
    @click.option(
        "--log-level",
        type=click.Choice(["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]),
        default=None,
        help="設定ファイル内のログレベルを上書きします。",
    )
    @click.option("--trace-lsp-communication", type=bool, is_flag=False, default=None, help="LSP通信をトレースするかどうか。")
    @click.option("--tool-timeout", type=float, default=None, help="設定ファイル内のツール実行タイムアウトを上書きします。")
    def start_mcp_server(
        project: str | None,
        project_file_arg: str | None,
        context: str,
        modes: tuple[str, ...],
        transport: Literal["stdio", "sse"],
        host: str,
        port: int,
        enable_web_dashboard: bool | None,
        enable_gui_log_window: bool | None,
        log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] | None,
        trace_lsp_communication: bool | None,
        tool_timeout: float | None,
    ) -> None:
        # initialize logging, using INFO level initially (will later be adjusted by SerenaAgent according to the config)
        #   * memory log handler (for use by GUI/Dashboard)
        #   * stream handler for stderr (for direct console output, which will also be captured by clients like Claude Desktop)
        #   * file handler
        # (Note that stdout must never be used for logging, as it is used by the MCP server to communicate with the client.)
        Logger.root.setLevel(logging.INFO)
        formatter = logging.Formatter(SERENA_LOG_FORMAT)
        memory_log_handler = MemoryLogHandler()
        Logger.root.addHandler(memory_log_handler)
        stderr_handler = logging.StreamHandler(stream=sys.stderr)
        stderr_handler.formatter = formatter
        Logger.root.addHandler(stderr_handler)
        log_path = SerenaPaths().get_next_log_file_path("mcp")
        file_handler = logging.FileHandler(log_path, mode="w")
        file_handler.formatter = formatter
        Logger.root.addHandler(file_handler)

        log.info("Serena MCPサーバーを初期化しています")
        log.info("ログを %s に保存しています", log_path)
        project_file = project_file_arg or project
        factory = SerenaMCPFactorySingleProcess(context=context, project=project_file, memory_log_handler=memory_log_handler)
        server = factory.create_mcp_server(
            host=host,
            port=port,
            modes=modes,
            enable_web_dashboard=enable_web_dashboard,
            enable_gui_log_window=enable_gui_log_window,
            log_level=log_level,
            trace_lsp_communication=trace_lsp_communication,
            tool_timeout=tool_timeout,
        )
        if project_file_arg:
            log.warning(
                "位置指定のプロジェクト引数は非推奨です。代わりに--projectを使用してください。使用された引数: %s",
                project_file,
            )
        log.info("MCPサーバーを起動しています…")
        server.run(transport=transport)

    @staticmethod
    @click.command("print-system-prompt", help="プロジェクトのシステムプロンプトを出力します。")
    @click.argument("project", type=click.Path(exists=True), default=os.getcwd(), required=False)
    @click.option(
        "--log-level",
        type=click.Choice(["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]),
        default="WARNING",
        help="プロンプト生成のログレベル。",
    )
    @click.option("--only-instructions", is_flag=True, help="接頭辞/接尾辞なしで、初期指示のみを出力します。")
    @click.option(
        "--context", type=str, default=DEFAULT_CONTEXT, show_default=True, help="組み込みのコンテキスト名またはカスタムコンテキストYAMLへのパス。"
    )
    @click.option(
        "--mode",
        "modes",
        type=str,
        multiple=True,
        default=DEFAULT_MODES,
        show_default=True,
        help="組み込みのモード名またはカスタムモードYAMLへのパス。",
    )
    def print_system_prompt(project: str, log_level: str, only_instructions: bool, context: str, modes: tuple[str, ...]) -> None:
        prefix = "Serenaのシンボリックツールへのアクセスが提供されます。以下にその使用方法の説明がありますので、考慮してください。"
        postfix = "上記の指示を理解し、タスクを受け取る準備ができたことを確認することから始めます。"
        from serena.tools.workflow_tools import InitialInstructionsTool

        lvl = logging.getLevelNamesMapping()[log_level.upper()]
        logging.configure(level=lvl)
        context_instance = SerenaAgentContext.load(context)
        mode_instances = [SerenaAgentMode.load(mode) for mode in modes]
        agent = SerenaAgent(
            project=os.path.abspath(project),
            serena_config=SerenaConfig(web_dashboard=False, log_level=lvl),
            context=context_instance,
            modes=mode_instances,
        )
        tool = agent.get_tool(InitialInstructionsTool)
        instr = tool.apply()
        if only_instructions:
            print(instr)
        else:
            print(f"{prefix}\n{instr}\n{postfix}")


class ModeCommands(AutoRegisteringGroup):
    """'mode'サブコマンドのグループ。"""

    def __init__(self) -> None:
        super().__init__(name="mode", help="Serenaモードを管理します。各コマンドの詳細については、`mode <command> --help`を実行してください。")

    @staticmethod
    @click.command("list", help="利用可能なモードを一覧表示します。")
    def list() -> None:
        mode_names = SerenaAgentMode.list_registered_mode_names()
        max_len_name = max(len(name) for name in mode_names) if mode_names else 20
        for name in mode_names:
            mode_yml_path = SerenaAgentMode.get_path(name)
            is_internal = Path(mode_yml_path).is_relative_to(SERENAS_OWN_MODE_YAMLS_DIR)
            descriptor = "(internal)" if is_internal else f"({mode_yml_path} にあります)"
            name_descr_string = f"{name:<{max_len_name + 4}}{descriptor}"
            click.echo(name_descr_string)

    @staticmethod
    @click.command("create", help="新しいモードを作成するか、内部モードをコピーします。")
    @click.option(
        "--name",
        "-n",
        type=str,
        default=None,
        help="新しいモードの名前。--from-internalが渡された場合、同じ名前のモードを作成するために空のままにすることができ、その場合、内部モードが上書きされます。",
    )
    @click.option("--from-internal", "from_internal", type=str, default=None, help="内部モードからコピーします。")
    def create(name: str, from_internal: str) -> None:
        if not (name or from_internal):
            raise click.UsageError("--nameまたは--from-internalの少なくとも1つを提供してください。")
        mode_name = name or from_internal
        dest = os.path.join(USER_MODE_YAMLS_DIR, f"{mode_name}.yml")
        src = (
            os.path.join(SERENAS_OWN_MODE_YAMLS_DIR, f"{from_internal}.yml")
            if from_internal
            else os.path.join(SERENAS_OWN_MODE_YAMLS_DIR, "mode.template.yml")
        )
        if not os.path.exists(src):
            raise FileNotFoundError(
                f"内部モード '{from_internal}' が {SERENAS_OWN_MODE_YAMLS_DIR} に見つかりません。利用可能なモード: {SerenaAgentMode.list_registered_mode_names()}"
            )
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copyfile(src, dest)
        click.echo(f"モード '{mode_name}' を {dest} に作成しました")
        _open_in_editor(dest)

    @staticmethod
    @click.command("edit", help="カスタムモードのYAMLファイルを編集します。")
    @click.argument("mode_name")
    def edit(mode_name: str) -> None:
        path = os.path.join(USER_MODE_YAMLS_DIR, f"{mode_name}.yml")
        if not os.path.exists(path):
            if mode_name in SerenaAgentMode.list_registered_mode_names(include_user_modes=False):
                click.echo(
                    f"モード '{mode_name}' は内部モードであり、直接編集することはできません。"
                    f"編集する前に 'mode create --from-internal {mode_name}' を使用して、それを上書きするカスタムモードを作成してください。"
                )
            else:
                click.echo(f"カスタムモード '{mode_name}' が見つかりません。'mode create --name {mode_name}' で作成してください。")
            return
        _open_in_editor(path)

    @staticmethod
    @click.command("delete", help="カスタムモードファイルを削除します。")
    @click.argument("mode_name")
    def delete(mode_name: str) -> None:
        path = os.path.join(USER_MODE_YAMLS_DIR, f"{mode_name}.yml")
        if not os.path.exists(path):
            click.echo(f"カスタムモード '{mode_name}' が見つかりません。")
            return
        os.remove(path)
        click.echo(f"カスタムモード '{mode_name}' を削除しました。")


class ContextCommands(AutoRegisteringGroup):
    """'context'サブコマンドのグループ。"""

    def __init__(self) -> None:
        super().__init__(
            name="context", help="Serenaコンテキストを管理します。各コマンドの詳細については、`context <command> --help`を実行してください。"
        )

    @staticmethod
    @click.command("list", help="利用可能なコンテキストを一覧表示します。")
    def list() -> None:
        context_names = SerenaAgentContext.list_registered_context_names()
        max_len_name = max(len(name) for name in context_names) if context_names else 20
        for name in context_names:
            context_yml_path = SerenaAgentContext.get_path(name)
            is_internal = Path(context_yml_path).is_relative_to(SERENAS_OWN_CONTEXT_YAMLS_DIR)
            descriptor = "(internal)" if is_internal else f"({context_yml_path} にあります)"
            name_descr_string = f"{name:<{max_len_name + 4}}{descriptor}"
            click.echo(name_descr_string)

    @staticmethod
    @click.command("create", help="新しいコンテキストを作成するか、内部コンテキストをコピーします。")
    @click.option(
        "--name",
        "-n",
        type=str,
        default=None,
        help="新しいコンテキストの名前。--from-internalが渡された場合、同じ名前のコンテキストを作成するために空のままにすることができ、その場合、内部コンテキストが上書きされます。",
    )
    @click.option("--from-internal", "from_internal", type=str, default=None, help="内部コンテキストからコピーします。")
    def create(name: str, from_internal: str) -> None:
        if not (name or from_internal):
            raise click.UsageError("--nameまたは--from-internalの少なくとも1つを提供してください。")
        ctx_name = name or from_internal
        dest = os.path.join(USER_CONTEXT_YAMLS_DIR, f"{ctx_name}.yml")
        src = (
            os.path.join(SERENAS_OWN_CONTEXT_YAMLS_DIR, f"{from_internal}.yml")
            if from_internal
            else os.path.join(SERENAS_OWN_CONTEXT_YAMLS_DIR, "context.template.yml")
        )
        if not os.path.exists(src):
            raise FileNotFoundError(
                f"内部コンテキスト '{from_internal}' が {SERENAS_OWN_CONTEXT_YAMLS_DIR} に見つかりません。利用可能なコンテキスト: {SerenaAgentContext.list_registered_context_names()}"
            )
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copyfile(src, dest)
        click.echo(f"コンテキスト '{ctx_name}' を {dest} に作成しました")
        _open_in_editor(dest)

    @staticmethod
    @click.command("edit", help="カスタムコンテキストのYAMLファイルを編集します。")
    @click.argument("context_name")
    def edit(context_name: str) -> None:
        path = os.path.join(USER_CONTEXT_YAMLS_DIR, f"{context_name}.yml")
        if not os.path.exists(path):
            if context_name in SerenaAgentContext.list_registered_context_names(include_user_contexts=False):
                click.echo(
                    f"コンテキスト '{context_name}' は内部コンテキストであり、直接編集することはできません。"
                    f"編集する前に 'context create --from-internal {context_name}' を使用して、それを上書きするカスタムコンテキストを作成してください。"
                )
            else:
                click.echo(f"カスタムコンテキスト '{context_name}' が見つかりません。'context create --name {context_name}' で作成してください。")
            return
        _open_in_editor(path)

    @staticmethod
    @click.command("delete", help="カスタムコンテキストファイルを削除します。")
    @click.argument("context_name")
    def delete(context_name: str) -> None:
        path = os.path.join(USER_CONTEXT_YAMLS_DIR, f"{context_name}.yml")
        if not os.path.exists(path):
            click.echo(f"カスタムコンテキスト '{context_name}' が見つかりません。")
            return
        os.remove(path)
        click.echo(f"カスタムコンテキスト '{context_name}' を削除しました。")


class SerenaConfigCommands(AutoRegisteringGroup):
    """'config'サブコマンドのグループ。"""

    def __init__(self) -> None:
        super().__init__(name="config", help="Serenaの設定を管理します。")

    @staticmethod
    @click.command(
        "edit", help="デフォルトのエディタでserena_config.ymlを編集します。設定ファイルが見つからない場合は、テンプレートから作成されます。"
    )
    def edit() -> None:
        config_path = os.path.join(SERENA_MANAGED_DIR_IN_HOME, "serena_config.yml")
        if not os.path.exists(config_path):
            SerenaConfig.generate_config_file(config_path)
        _open_in_editor(config_path)


class ProjectCommands(AutoRegisteringGroup):
    """'project'サブコマンドのグループ。"""

    def __init__(self) -> None:
        super().__init__(
            name="project", help="Serenaプロジェクトを管理します。各コマンドの詳細については、`project <command> --help`を実行してください。"
        )

    @staticmethod
    @click.command("generate-yml", help="project.ymlファイルを生成します。")
    @click.argument("project_path", type=click.Path(exists=True, file_okay=False), default=os.getcwd())
    @click.option("--language", type=str, default=None, help="プログラミング言語。指定しない場合は推測されます。")
    def generate_yml(project_path: str, language: str | None = None) -> None:
        yml_path = os.path.join(project_path, ProjectConfig.rel_path_to_project_yml())
        if os.path.exists(yml_path):
            raise FileExistsError(f"プロジェクトファイル {yml_path} は既に存在します。")
        lang_inst = None
        if language:
            try:
                lang_inst = Language[language.upper()]
            except KeyError:
                all_langs = [l.name.lower() for l in Language.iter_all(include_experimental=True)]
                raise ValueError(f"不明な言語 '{language}'。サポートされている言語: {all_langs}")
        generated_conf = ProjectConfig.autogenerate(project_root=project_path, project_language=lang_inst)
        print(f"言語 {generated_conf.language.value} のproject.ymlを {yml_path} に生成しました。")

    @staticmethod
    @click.command("index", help="シンボルをLSPキャッシュに保存してプロジェクトをインデックス化します。")
    @click.argument("project", type=click.Path(exists=True), default=os.getcwd(), required=False)
    @click.option(
        "--log-level",
        type=click.Choice(["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]),
        default="WARNING",
        help="インデックス作成のログレベル。",
    )
    @click.option("--timeout", type=float, default=10, help="単一ファイルのインデックス作成のタイムアウト。")
    def index(project: str, log_level: str, timeout: float) -> None:
        ProjectCommands._index_project(project, log_level, timeout=timeout)

    @staticmethod
    @click.command("index-deprecated", help="非推奨のエイリアス 'serena project index'。")
    @click.argument("project", type=click.Path(exists=True), default=os.getcwd(), required=False)
    @click.option("--log-level", type=click.Choice(["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]), default="WARNING")
    @click.option("--timeout", type=float, default=10, help="単一ファイルのインデックス作成のタイムアウト。")
    def index_deprecated(project: str, log_level: str, timeout: float) -> None:
        click.echo("非推奨！代わりに `serena project index` を使用してください。")
        ProjectCommands._index_project(project, log_level, timeout=timeout)

    @staticmethod
    def _index_project(project: str, log_level: str, timeout: float) -> None:
        lvl = logging.getLevelNamesMapping()[log_level.upper()]
        logging.configure(level=lvl)
        proj = Project.load(os.path.abspath(project))
        click.echo(f"プロジェクト {project} のシンボルをインデックス化しています…")
        ls = proj.create_language_server(log_level=lvl, ls_timeout=timeout)
        log_file = os.path.join(project, ".serena", "logs", "indexing.txt")

        collected_exceptions: list[Exception] = []
        files_failed = []
        with ls.start_server():
            files = proj.gather_source_files()
            for i, f in enumerate(tqdm(files, desc="インデックス化")):
                try:
                    ls.request_document_symbols(f, include_body=False)
                    ls.request_document_symbols(f, include_body=True)
                except Exception as e:
                    log.error(f"{f} のインデックス化に失敗しました。続行します。")
                    collected_exceptions.append(e)
                    files_failed.append(f)
                if (i + 1) % 10 == 0:
                    ls.save_cache()
            ls.save_cache()
        click.echo(f"シンボルを {ls.cache_path} に保存しました")
        if len(files_failed) > 0:
            os.makedirs(os.path.dirname(log_file), exist_ok=True)
            with open(log_file, "w") as f:
                for file, exception in zip(files_failed, collected_exceptions, strict=True):
                    f.write(f"{file}\n")
                    f.write(f"{exception}\n")
            click.echo(f"{len(files_failed)} 個のファイルのインデックス化に失敗しました。詳細は以下を参照してください:\n{log_file}")

    @staticmethod
    @click.command("is_ignored_path", help="パスがプロジェクト設定によって無視されるかどうかを確認します。")
    @click.argument("path", type=click.Path(exists=False, file_okay=True, dir_okay=True))
    @click.argument("project", type=click.Path(exists=True, file_okay=False, dir_okay=True), default=os.getcwd())
    def is_ignored_path(path: str, project: str) -> None:
        """
        指定されたパスがプロジェクト設定によって無視されるかどうかを確認します。

        :param path: 確認するパス。
        :param project: プロジェクトディレクトリへのパス。デフォルトは現在の作業ディレクトリ。
        """
        proj = Project.load(os.path.abspath(project))
        if os.path.isabs(path):
            path = os.path.relpath(path, start=proj.project_root)
        is_ignored = proj.is_ignored_path(path)
        click.echo(f"パス '{path}' はプロジェクト設定によって無視され{'ます' if is_ignored else 'ません'}。")

    @staticmethod
    @click.command("index-file", help="シンボルをLSPキャッシュに保存して単一ファイルをインデックス化します。")
    @click.argument("file", type=click.Path(exists=True, file_okay=True, dir_okay=False))
    @click.argument("project", type=click.Path(exists=True, file_okay=False, dir_okay=True), default=os.getcwd())
    @click.option("--verbose", "-v", is_flag=True, help="インデックス化されたシンボルに関する詳細情報を出力します。")
    def index_file(file: str, project: str, verbose: bool) -> None:
        """
        デバッグに役立つ、シンボルをLSPキャッシュに保存して単一ファイルをインデックス化します。
        :param file: インデックス化するファイルへのパス。プロジェクトディレクトリ内にある必要があります。
        :param project: プロジェクトディレクトリへのパス。デフォルトは現在の作業ディレクトリ。
        :param verbose: 設定されている場合、インデックス化されたシンボルに関する詳細情報を出力します。
        """
        proj = Project.load(os.path.abspath(project))
        if os.path.isabs(file):
            file = os.path.relpath(file, start=proj.project_root)
        if proj.is_ignored_path(file, ignore_non_source_files=True):
            click.echo(f"'{file}' は無視されるか、プロジェクト設定によって非コードファイルとして宣言されているため、インデックス化しません。")
            exit(1)
        ls = proj.create_language_server()
        with ls.start_server():
            symbols, _ = ls.request_document_symbols(file, include_body=False)
            ls.request_document_symbols(file, include_body=True)
            if verbose:
                click.echo(f"ファイル '{file}' のシンボル:")
                for symbol in symbols:
                    click.echo(f"  - {symbol['name']} at line {symbol['selectionRange']['start']['line']} of kind {symbol['kind']}")
            ls.save_cache()
            click.echo(f"ファイル '{file}' のインデックス化に成功し、{len(symbols)} 個のシンボルを {ls.cache_path} に保存しました。")

    @staticmethod
    @click.command("health-check", help="プロジェクトのツールと言語サーバーの包括的なヘルスチェックを実行します。")
    @click.argument("project", type=click.Path(exists=True, file_okay=False, dir_okay=True), default=os.getcwd())
    def health_check(project: str) -> None:
        """
        Perform a comprehensive health check of the project's tools and language server.

        :param project: path to the project directory, defaults to the current working directory.
        """
        # NOTE: completely written by Claude Code, only functionality was reviewed, not implementation
        logging.configure(level=logging.INFO)
        project_path = os.path.abspath(project)
        proj = Project.load(project_path)

        # Create log file with timestamp
        timestamp = datetime_tag()
        log_dir = os.path.join(project_path, ".serena", "logs", "health-checks")
        os.makedirs(log_dir, exist_ok=True)
        log_file = os.path.join(log_dir, f"health_check_{timestamp}.log")

        with FileLoggerContext(log_file, append=False, enabled=True):
            log.info("プロジェクトのヘルスチェックを開始します: %s", project_path)

            try:
                # ダッシュボードを無効にしてSerenaAgentを作成
                log.info("ダッシュボードを無効にしてSerenaAgentを作成しています...")
                config = SerenaConfig(gui_log_window_enabled=False, web_dashboard=False)
                agent = SerenaAgent(project=project_path, serena_config=config)
                log.info("SerenaAgentが正常に作成されました")

                # 解析可能な最初の空でないファイルを見つける
                log.info("解析可能なファイルを検索しています...")
                files = proj.gather_source_files()
                target_file = None

                for file_path in files:
                    try:
                        full_path = os.path.join(project_path, file_path)
                        if os.path.getsize(full_path) > 0:
                            target_file = file_path
                            log.info("解析可能なファイルが見つかりました: %s", target_file)
                            break
                    except (OSError, FileNotFoundError):
                        continue

                if not target_file:
                    log.error("プロジェクト内に解析可能なファイルが見つかりません")
                    click.echo("❌ ヘルスチェックに失敗しました: 解析可能なファイルが見つかりません")
                    click.echo(f"ログは次の場所に保存されました: {log_file}")
                    return

                # エージェントからツールを取得
                overview_tool = agent.get_tool(GetSymbolsOverviewTool)
                find_symbol_tool = agent.get_tool(FindSymbolTool)
                find_refs_tool = agent.get_tool(FindReferencingSymbolsTool)
                search_pattern_tool = agent.get_tool(SearchForPatternTool)

                # テスト1：シンボルの概要を取得
                log.info("ファイルでGetSymbolsOverviewToolをテストしています: %s", target_file)
                overview_result = agent.execute_task(lambda: overview_tool.apply(target_file))
                overview_data = json.loads(overview_result)
                log.info("GetSymbolsOverviewToolは %d 個のシンボルを返しました", len(overview_data))

                if not overview_data:
                    log.error("ファイル %s にシンボルが見つかりません", target_file)
                    click.echo("❌ ヘルスチェックに失敗しました: ターゲットファイルにシンボルが見つかりません")
                    click.echo(f"ログは次の場所に保存されました: {log_file}")
                    return

                # 適切なシンボルを抽出（変数よりもクラスまたは関数を優先）
                # LSPシンボルの種類: 5=class, 12=function, 6=method, 9=constructor
                preferred_kinds = [5, 12, 6, 9]  # class, function, method, constructor

                selected_symbol = None
                for symbol in overview_data:
                    if symbol.get("kind") in preferred_kinds:
                        selected_symbol = symbol
                        break

                # 優先シンボルが見つからない場合は、最初に使用可能なシンボルを使用
                if not selected_symbol:
                    selected_symbol = overview_data[0]
                    log.info("クラスまたは関数が見つからなかったため、最初に使用可能なシンボルを使用します")

                symbol_name = selected_symbol.get("name_path", "unknown")
                symbol_kind = selected_symbol.get("kind", "unknown")
                log.info("テストに使用するシンボル: %s (種類: %d)", symbol_name, symbol_kind)

                # テスト2：FindSymbolTool
                log.info("シンボル %s のFindSymbolToolをテストしています", symbol_name)
                find_symbol_result = agent.execute_task(
                    lambda: find_symbol_tool.apply(symbol_name, relative_path=target_file, include_body=True)
                )
                find_symbol_data = json.loads(find_symbol_result)
                log.info("FindSymbolToolはシンボル %s に対して %d 件の一致を見つけました", len(find_symbol_data), symbol_name)

                # テスト3：FindReferencingSymbolsTool
                log.info("シンボル %s のFindReferencingSymbolsToolをテストしています", symbol_name)
                try:
                    find_refs_result = agent.execute_task(lambda: find_refs_tool.apply(symbol_name, relative_path=target_file))
                    find_refs_data = json.loads(find_refs_result)
                    log.info("FindReferencingSymbolsToolはシンボル %s に対して %d 件の参照を見つけました", len(find_refs_data), symbol_name)
                except Exception as e:
                    log.warning("シンボル %s のFindReferencingSymbolsToolが失敗しました: %s", symbol_name, str(e))
                    find_refs_data = []

                # テスト4：参照を検証するためのSearchForPatternTool
                log.info("パターン %s のSearchForPatternToolをテストしています", symbol_name)
                try:
                    search_result = agent.execute_task(
                        lambda: search_pattern_tool.apply(substring_pattern=symbol_name, restrict_search_to_code_files=True)
                    )
                    search_data = json.loads(search_result)
                    pattern_matches = sum(len(matches) for matches in search_data.values())
                    log.info("SearchForPatternToolは %s に対して %d 件のパターン一致を見つけました", pattern_matches, symbol_name)
                except Exception as e:
                    log.warning("パターン %s のSearchForPatternToolが失敗しました: %s", symbol_name, str(e))
                    pattern_matches = 0

                # ツールが期待どおりに機能したことを確認
                tools_working = True
                if not find_symbol_data:
                    log.error("FindSymbolToolは結果を返しませんでした")
                    tools_working = False

                if len(find_refs_data) == 0 and pattern_matches == 0:
                    log.warning("FindReferencingSymbolsToolとSearchForPatternToolの両方が一致を見つけませんでした - 問題を示している可能性があります")

                log.info("ヘルスチェックが正常に完了しました")

                if tools_working:
                    click.echo("✅ ヘルスチェックに合格しました - すべてのツールが正常に機能しています")
                else:
                    click.echo("⚠️  ヘルスチェックは警告付きで完了しました - 詳細はログを確認してください")

            except Exception as e:
                log.exception("ヘルスチェックが例外で失敗しました: %s", str(e))
                click.echo(f"❌ ヘルスチェックに失敗しました: {e!s}")

            finally:
                click.echo(f"ログは次の場所に保存されました: {log_file}")


class ToolCommands(AutoRegisteringGroup):
    """'tool'サブコマンドのグループ。"""

    def __init__(self) -> None:
        super().__init__(
            name="tools",
            help="Serenaのツールに関連するコマンド。各コマンドの詳細については、`serena tools <command> --help`を実行してください。",
        )

    @staticmethod
    @click.command(
        "list",
        help="デフォルトでアクティブなツール（プロジェクトでアクティブなツールだけでなく）の概要を出力します。すべてのツールを表示するには、`--all / -a`を渡してください。",
    )
    @click.option("--quiet", "-q", is_flag=True)
    @click.option("--all", "-a", "include_optional", is_flag=True, help="デフォルトで有効になっていないツールを含む、すべてのツールを一覧表示します。")
    @click.option("--only-optional", is_flag=True, help="オプションのツール（デフォルトで有効になっていないツール）のみを一覧表示します。")
    def list(quiet: bool = False, include_optional: bool = False, only_optional: bool = False) -> None:
        tool_registry = ToolRegistry()
        if quiet:
            if only_optional:
                tool_names = tool_registry.get_tool_names_optional()
            elif include_optional:
                tool_names = tool_registry.get_tool_names()
            else:
                tool_names = tool_registry.get_tool_names_default_enabled()
            for tool_name in tool_names:
                click.echo(tool_name)
        else:
            ToolRegistry().print_tool_overview(include_optional=include_optional, only_optional=only_optional)

    @staticmethod
    @click.command(
        "description",
        help="ツールの説明を出力します。オプションで特定のコンテキストを指定できます（後者はデフォルトの説明を変更する場合があります）。",
    )
    @click.argument("tool_name", type=str)
    @click.option("--context", type=str, default=None, help="コンテキスト名またはコンテキストファイルへのパス。")
    def description(tool_name: str, context: str | None = None) -> None:
        # Load the context
        serena_context = None
        if context:
            serena_context = SerenaAgentContext.load(context)

        agent = SerenaAgent(
            project=None,
            serena_config=SerenaConfig(web_dashboard=False, log_level=logging.INFO),
            context=serena_context,
        )
        tool = agent.get_tool_by_name(tool_name)
        mcp_tool = SerenaMCPFactory.make_mcp_tool(tool)
        click.echo(mcp_tool.description)


class PromptCommands(AutoRegisteringGroup):
    def __init__(self) -> None:
        super().__init__(name="prompts", help="コンテキストとモード外のSerenaのプロンプトに関連するコマンド。")

    @staticmethod
    def _get_user_prompt_yaml_path(prompt_yaml_name: str) -> str:
        os.makedirs(PROMPT_TEMPLATES_DIR_IN_USER_HOME, exist_ok=True)
        return os.path.join(PROMPT_TEMPLATES_DIR_IN_USER_HOME, prompt_yaml_name)

    @staticmethod
    @click.command("list", help="プロンプトの定義に使用されるyamlを一覧表示します。")
    def list() -> None:
        serena_prompt_yaml_names = [os.path.basename(f) for f in glob.glob(PROMPT_TEMPLATES_DIR_INTERNAL + "/*.yml")]
        for prompt_yaml_name in serena_prompt_yaml_names:
            user_prompt_yaml_path = PromptCommands._get_user_prompt_yaml_path(prompt_yaml_name)
            if os.path.exists(user_prompt_yaml_path):
                click.echo(f"{user_prompt_yaml_path} は {prompt_yaml_name} のデフォルトプロンプトとマージされました")
            else:
                click.echo(prompt_yaml_name)

    @staticmethod
    @click.command("create-override", help="Serenaのプロンプトをカスタマイズするために、内部プロンプトyamlのオーバーライドを作成します。")
    @click.argument("prompt_yaml_name")
    def create_override(prompt_yaml_name: str) -> None:
        """
        :param prompt_yaml_name: オーバーライドしたいプロンプトのyaml名。有効なプロンプトyaml名を見つけるには、`list`コマンドを呼び出してください。
        :return:
        """
        # for convenience, we can pass names without .yml
        if not prompt_yaml_name.endswith(".yml"):
            prompt_yaml_name = prompt_yaml_name + ".yml"
        user_prompt_yaml_path = PromptCommands._get_user_prompt_yaml_path(prompt_yaml_name)
        if os.path.exists(user_prompt_yaml_path):
            raise FileExistsError(f"{user_prompt_yaml_path} は既に存在します。")
        serena_prompt_yaml_path = os.path.join(PROMPT_TEMPLATES_DIR_INTERNAL, prompt_yaml_name)
        shutil.copyfile(serena_prompt_yaml_path, user_prompt_yaml_path)
        _open_in_editor(user_prompt_yaml_path)

    @staticmethod
    @click.command("edit-override", help="既存のプロンプトオーバーライドファイルを編集します。")
    @click.argument("prompt_yaml_name")
    def edit_override(prompt_yaml_name: str) -> None:
        """
        :param prompt_yaml_name: 編集するプロンプトオーバーライドのyaml名。
        :return:
        """
        # for convenience, we can pass names without .yml
        if not prompt_yaml_name.endswith(".yml"):
            prompt_yaml_name = prompt_yaml_name + ".yml"
        user_prompt_yaml_path = PromptCommands._get_user_prompt_yaml_path(prompt_yaml_name)
        if not os.path.exists(user_prompt_yaml_path):
            click.echo(f"オーバーライドファイル '{prompt_yaml_name}' が見つかりません。'prompts create-override {prompt_yaml_name}' で作成してください。")
            return
        _open_in_editor(user_prompt_yaml_path)

    @staticmethod
    @click.command("list-overrides", help="既存のプロンプトオーバーライドファイルを一覧表示します。")
    def list_overrides() -> None:
        os.makedirs(PROMPT_TEMPLATES_DIR_IN_USER_HOME, exist_ok=True)
        serena_prompt_yaml_names = [os.path.basename(f) for f in glob.glob(PROMPT_TEMPLATES_DIR_INTERNAL + "/*.yml")]
        override_files = glob.glob(os.path.join(PROMPT_TEMPLATES_DIR_IN_USER_HOME, "*.yml"))
        for file_path in override_files:
            if os.path.basename(file_path) in serena_prompt_yaml_names:
                click.echo(file_path)

    @staticmethod
    @click.command("delete-override", help="プロンプトオーバーライドファイルを削除します。")
    @click.argument("prompt_yaml_name")
    def delete_override(prompt_yaml_name: str) -> None:
        """

        :param prompt_yaml_name:  削除するプロンプトオーバーライドのyaml名。
        :return:
        """
        # for convenience, we can pass names without .yml
        if not prompt_yaml_name.endswith(".yml"):
            prompt_yaml_name = prompt_yaml_name + ".yml"
        user_prompt_yaml_path = PromptCommands._get_user_prompt_yaml_path(prompt_yaml_name)
        if not os.path.exists(user_prompt_yaml_path):
            click.echo(f"オーバーライドファイル '{prompt_yaml_name}' が見つかりません。")
            return
        os.remove(user_prompt_yaml_path)
        click.echo(f"オーバーライドファイル '{prompt_yaml_name}' を削除しました。")


# Expose groups so we can reference them in pyproject.toml
mode = ModeCommands()
context = ContextCommands()
project = ProjectCommands()
config = SerenaConfigCommands()
tools = ToolCommands()
prompts = PromptCommands()

# Expose toplevel commands for the same reason
top_level = TopLevelCommands()
start_mcp_server = top_level.start_mcp_server
index_project = project.index_deprecated

# needed for the help script to work - register all subcommands to the top-level group
for subgroup in (mode, context, project, config, tools, prompts):
    top_level.add_command(subgroup)


def get_help() -> str:
    """Retrieve the help text for the top-level Serena CLI."""
    return top_level.get_help(click.Context(top_level, info_name="serena"))
