import json

from serena.config.context_mode import SerenaAgentMode
from serena.tools import Tool, ToolMarkerDoesNotRequireActiveProject, ToolMarkerOptional


class ActivateProjectTool(Tool, ToolMarkerDoesNotRequireActiveProject):
    """
    名前でプロジェクトをアクティブ化します。
    """

    def apply(self, project: str) -> str:
        """
        指定された名前のプロジェクトをアクティブ化します。

        :param project: アクティブ化する登録済みプロジェクトの名前、またはプロジェクトディレクトリへのパス
        """
        active_project = self.agent.activate_project_from_path_or_name(project)
        if active_project.is_newly_created:
            result_str = (
                f"'{active_project.project_name}' という名前の新しいプロジェクトを {active_project.project_root} に作成してアクティブ化しました。言語: {active_project.project_config.language.value}。"
                "後で名前でこのプロジェクトをアクティブ化できます。\n"
                f"プロジェクトのSerena設定は {active_project.path_to_project_yml()} にあります。特に、プロジェクト名と初期プロンプトを編集するとよいでしょう。"
            )
        else:
            result_str = f"'{active_project.project_name}' という名前の既存のプロジェクトを {active_project.project_root} でアクティブ化しました。言語: {active_project.project_config.language.value}"

        if active_project.project_config.initial_prompt:
            result_str += f"\n追加のプロジェクト情報:\n {active_project.project_config.initial_prompt}"
        result_str += (
            f"\n利用可能なメモリ:\n {json.dumps(list(self.memories_manager.list_memories()))}"
            + "これらのメモリを直接読むのではなく、タスクに必要であれば後で `read_memory` ツールを使って読んでください。"
        )
        result_str += f"\n利用可能なツール:\n {json.dumps(self.agent.get_active_tool_names())}"
        return result_str


class RemoveProjectTool(Tool, ToolMarkerDoesNotRequireActiveProject, ToolMarkerOptional):
    """
    Serena設定からプロジェクトを削除します。
    """

    def apply(self, project_name: str) -> str:
        """
        Serena設定からプロジェクトを削除します。

        :param project_name: 削除するプロジェクトの名前
        """
        self.agent.serena_config.remove_project(project_name)
        return f"プロジェクト '{project_name}' を設定から正常に削除しました。"


class SwitchModesTool(Tool, ToolMarkerOptional):
    """
    名前のリストを提供することでモードをアクティブ化します
    """

    def apply(self, modes: list[str]) -> str:
        """
        ["editing", "interactive"] や ["planning", "one-shot"] のように、目的のモードをアクティブ化します

        :param modes: アクティブ化するモードの名前
        """
        mode_instances = [SerenaAgentMode.load(mode) for mode in modes]
        self.agent.set_modes(mode_instances)

        # Inform the Agent about the activated modes and the currently active tools
        result_str = f"モードを正常にアクティブ化しました: {', '.join([mode.name for mode in mode_instances])}" + "\n"
        result_str += "\n".join([mode_instance.prompt for mode_instance in mode_instances]) + "\n"
        result_str += f"現在アクティブなツール: {', '.join(self.agent.get_active_tool_names())}"
        return result_str


class GetCurrentConfigTool(Tool, ToolMarkerOptional):
    """
    エージェントの現在の設定（アクティブおよび利用可能なプロジェクト、ツール、コンテキスト、モードを含む）を出力します。
    """

    def apply(self) -> str:
        """
        エージェントの現在の設定（アクティブおよび利用可能なプロジェクト、ツール、コンテキスト、モードを含む）を出力します。
        """
        return self.agent.get_current_config_overview()
