"""
File and file system-related tools, specifically for
  * listing directory contents
  * reading files
  * creating files
  * editing at the file level
"""

import json
import os
import re
from collections import defaultdict
from fnmatch import fnmatch
from pathlib import Path

from serena.text_utils import search_files
from serena.tools import SUCCESS_RESULT, EditedFileContext, Tool, ToolMarkerCanEdit, ToolMarkerOptional
from serena.util.file_system import scan_directory


class ReadFileTool(Tool):
    """
    プロジェクトディレクトリ内のファイルを読み取ります。
    """

    def apply(self, relative_path: str, start_line: int = 0, end_line: int | None = None, max_answer_chars: int = -1) -> str:
        """
        指定されたファイルまたはその一部を読み取ります。一般的に、探しているシンボルがわかっている場合は、
        find_symbolやfind_referencing_symbolsのようなシンボリック操作が推奨されます。

        :param relative_path: 読み取るファイルの相対パス
        :param start_line: 取得する最初の行の0ベースのインデックス。
        :param end_line: 取得する最後の行の0ベースのインデックス（両端を含む）。Noneの場合、ファイルの最後まで読み取ります。
        :param max_answer_chars: ファイル（チャンク）がこの文字数より長い場合、
            内容は返されません。タスクに必要なコンテンツを取得する他の方法が本当にない限り、調整しないでください。
        :return: 指定された相対パスにあるファイルの全文
        """
        self.project.validate_relative_path(relative_path)

        result = self.project.read_file(relative_path)
        result_lines = result.splitlines()
        if end_line is None:
            result_lines = result_lines[start_line:]
        else:
            self.lines_read.add_lines_read(relative_path, (start_line, end_line))
            result_lines = result_lines[start_line : end_line + 1]
        result = "\n".join(result_lines)

        return self._limit_length(result, max_answer_chars)


class CreateTextFileTool(Tool, ToolMarkerCanEdit):
    """
    プロジェクトディレクトリにファイルを作成/上書きします。
    """

    def apply(self, relative_path: str, content: str) -> str:
        """
        新しいファイルを書き込むか、既存のファイルを上書きします。

        :param relative_path: 作成するファイルの相対パス
        :param content: ファイルに書き込む（utf-8エンコードされた）コンテンツ
        :return: 成功または失敗を示すメッセージ
        """
        project_root = self.get_project_root()
        abs_path = (Path(project_root) / relative_path).resolve()
        will_overwrite_existing = abs_path.exists()

        if will_overwrite_existing:
            self.project.validate_relative_path(relative_path)
        else:
            assert abs_path.is_relative_to(
                self.get_project_root()
            ), f"プロジェクトディレクトリ外にファイルを作成できません。取得したパス: {relative_path=}"

        abs_path.parent.mkdir(parents=True, exist_ok=True)
        abs_path.write_text(content, encoding="utf-8")
        answer = f"ファイルが作成されました: {relative_path}。"
        if will_overwrite_existing:
            answer += " 既存のファイルを上書きしました。"
        return json.dumps(answer)


class ListDirTool(Tool):
    """
    指定されたディレクトリ内のファイルとディレクトリを（オプションで再帰的に）一覧表示します。
    """

    def apply(self, relative_path: str, recursive: bool, max_answer_chars: int = -1) -> str:
        """
        指定されたディレクトリ内の、gitで無視されていないすべてのファイルとディレクトリを（オプションで再帰的に）一覧表示します。

        :param relative_path: 一覧表示するディレクトリの相対パス。プロジェクトルートをスキャンするには "." を渡します。
        :param recursive: サブディレクトリを再帰的にスキャンするかどうか
        :param max_answer_chars: 出力がこの文字数より長い場合、
            内容は返されません。-1は設定のデフォルト値が使用されることを意味します。
            タスクに必要なコンテンツを取得する他の方法が本当にない限り、調整しないでください。
        :return: 指定されたディレクトリ内のディレクトリとファイルの名前を持つJSONオブジェクト
        """
        # Check if the directory exists before validation
        if not self.project.relative_path_exists(relative_path):
            error_info = {
                "error": f"ディレクトリが見つかりません: {relative_path}",
                "project_root": self.get_project_root(),
                "hint": "パスがプロジェクトルートからの相対パスとして正しいか確認してください",
            }
            return json.dumps(error_info)

        self.project.validate_relative_path(relative_path)

        dirs, files = scan_directory(
            os.path.join(self.get_project_root(), relative_path),
            relative_to=self.get_project_root(),
            recursive=recursive,
            is_ignored_dir=self.project.is_ignored_path,
            is_ignored_file=self.project.is_ignored_path,
        )

        result = json.dumps({"dirs": dirs, "files": files})
        return self._limit_length(result, max_answer_chars)


class FindFileTool(Tool):
    """
    指定された相対パスでファイルを検索します
    """

    def apply(self, file_mask: str, relative_path: str) -> str:
        """
        指定された相対パス内で、指定されたファイルマスクに一致するgitで無視されていないファイルを検索します

        :param file_mask: 検索するファイル名またはファイルマスク（ワイルドカード * または ? を使用）
        :param relative_path: 検索するディレクトリの相対パス。プロジェクトルートをスキャンするには "." を渡します
        :return: 一致するファイルのリストを持つJSONオブジェクト
        """
        self.project.validate_relative_path(relative_path)

        dir_to_scan = os.path.join(self.get_project_root(), relative_path)

        # find the files by ignoring everything that doesn't match
        def is_ignored_file(abs_path: str) -> bool:
            if self.project.is_ignored_path(abs_path):
                return True
            filename = os.path.basename(abs_path)
            return not fnmatch(filename, file_mask)

        dirs, files = scan_directory(
            path=dir_to_scan,
            recursive=True,
            is_ignored_dir=self.project.is_ignored_path,
            is_ignored_file=is_ignored_file,
            relative_to=self.get_project_root(),
        )

        result = json.dumps({"files": files})
        return result


class ReplaceRegexTool(Tool, ToolMarkerCanEdit):
    """
    正規表現を使用してファイル内のコンテンツを置換します。
    """

    def apply(
        self,
        relative_path: str,
        regex: str,
        repl: str,
        allow_multiple_occurrences: bool = False,
    ) -> str:
        r"""
        指定された正規表現の1つ以上の出現箇所を置換します。
        これは、シンボルレベルのツールが適切でない場合にファイル内のコンテンツを置換するための推奨される方法です。
        "置換するテキストの開始.*?終了" の形式の簡潔な正規表現を提供することで、
        コードの大きなセクションでも置換できます。
        特に複数行にまたがる場合は、置換するコードの正確な内容を指定するのを避けるために、
        常にワイルドカードを使用するようにしてください。

        重要：適切な場合はワイルドカードを使用することを忘れないでください！代わりにワイルドカードを使用せずに長い正規表現を書くと、私は非常に不満になります！

        :param relative_path: ファイルへの相対パス
        :param regex: 置換されるPython形式の正規表現。
            ドットはすべての文字に一致し、複数行のマッチングが有効です。
        :param repl: 一致したコンテンツを置換する文字列。
            \1、\2などの後方参照を含む場合があります。
            特殊文字を適切にエスケープしてください（例：リテラルの `\n` には `\\n` を使用）。
        :param allow_multiple_occurrences: Trueの場合、正規表現はファイル内で複数回一致する可能性があり、
            そのすべてが置換されます。
            Falseに設定されていて正規表現が複数回一致する場合、エラーが返されます
            （そして、修正された、より具体的な正規表現で再試行できます）。
        """
        self.project.validate_relative_path(relative_path)
        with EditedFileContext(relative_path, self.agent) as context:
            original_content = context.get_original_content()
            updated_content, n = re.subn(regex, repl, original_content, flags=re.DOTALL | re.MULTILINE)
            if n == 0:
                return f"エラー: 正規表現 '{regex}' に一致するものがファイル '{relative_path}' に見つかりませんでした。"
            if not allow_multiple_occurrences and n > 1:
                return (
                    f"エラー: 正規表現 '{regex}' はファイル '{relative_path}' で {n} 回一致しました。"
                    "これが予想される場合は、正規表現をより具体的に修正するか、allow_multiple_occurrencesを有効にしてください。"
                )
            context.set_updated_content(updated_content)
        return SUCCESS_RESULT


class DeleteLinesTool(Tool, ToolMarkerCanEdit, ToolMarkerOptional):
    """
    ファイル内の行の範囲を削除します。
    """

    def apply(
        self,
        relative_path: str,
        start_line: int,
        end_line: int,
    ) -> str:
        """
        ファイル内の指定された行を削除します。
        操作の正しさを検証するために、`read_file`ツールを使用して同じ行範囲が以前に読み取られている必要があります。

        :param relative_path: ファイルへの相対パス
        :param start_line: 削除する最初の行の0ベースのインデックス
        :param end_line: 削除する最後の行の0ベースのインデックス
        """
        if not self.lines_read.were_lines_read(relative_path, (start_line, end_line)):
            read_lines_tool = self.agent.get_tool(ReadFileTool)
            return f"エラー: 最初に `{read_lines_tool.get_name_from_cls()}` を呼び出して、影響を受ける行を正確に読み取る必要があります。"
        code_editor = self.create_code_editor()
        code_editor.delete_lines(relative_path, start_line, end_line)
        return SUCCESS_RESULT


class ReplaceLinesTool(Tool, ToolMarkerCanEdit, ToolMarkerOptional):
    """
    ファイル内の行の範囲を新しいコンテンツに置き換えます。
    """

    def apply(
        self,
        relative_path: str,
        start_line: int,
        end_line: int,
        content: str,
    ) -> str:
        """
        指定されたファイル内の指定された行範囲を置き換えます。
        操作の正しさを検証するために、`read_file`ツールを使用して同じ行範囲が以前に読み取られている必要があります。

        :param relative_path: ファイルへの相対パス
        :param start_line: 削除する最初の行の0ベースのインデックス
        :param end_line: 削除する最後の行の0ベースのインデックス
        :param content: 挿入するコンテンツ
        """
        if not content.endswith("\n"):
            content += "\n"
        result = self.agent.get_tool(DeleteLinesTool).apply(relative_path, start_line, end_line)
        if result != SUCCESS_RESULT:
            return result
        self.agent.get_tool(InsertAtLineTool).apply(relative_path, start_line, content)
        return SUCCESS_RESULT


class InsertAtLineTool(Tool, ToolMarkerCanEdit, ToolMarkerOptional):
    """
    ファイル内の指定された行にコンテンツを挿入します。
    """

    def apply(
        self,
        relative_path: str,
        line: int,
        content: str,
    ) -> str:
        """
        指定された行に指定されたコンテンツを挿入し、その行の既存のコンテンツを下に移動します。
        一般的に、探しているシンボルがわかっている場合は、insert_after_symbolやinsert_before_symbolのようなシンボリック挿入操作が推奨されます。
        ただし、これは長いシンボルの本体の小さなターゲット編集（本体全体を置き換えることなく）にも役立ちます。

        :param relative_path: ファイルへの相対パス
        :param line: コンテンツを挿入する行の0ベースのインデックス
        :param content: 挿入するコンテンツ
        """
        if not content.endswith("\n"):
            content += "\n"
        code_editor = self.create_code_editor()
        code_editor.insert_at_line(relative_path, line, content)
        return SUCCESS_RESULT


class SearchForPatternTool(Tool):
    """
    プロジェクト内でパターンを検索します。
    """

    def apply(
        self,
        substring_pattern: str,
        context_lines_before: int = 0,
        context_lines_after: int = 0,
        paths_include_glob: str = "",
        paths_exclude_glob: str = "",
        relative_path: str = "",
        restrict_search_to_code_files: bool = False,
        max_answer_chars: int = -1,
    ) -> str:
        """
        コードベース内の任意のパターンの柔軟な検索を提供します。
        非コードファイル内を検索する可能性も含みます。
        一般的に、探しているシンボルがわかっている場合は、find_symbolやfind_referencing_symbolsのような
        シンボリック操作が推奨されます。

        パターンマッチングロジック:
            一致ごとに、返される結果には、部分文字列パターンが見つかった完全な行と、
            オプションでその前後のいくつかの行が含まれます。パターンはDOTALLでコンパイルされます。
            つまり、ドットは改行を含むすべての文字に一致します。
            これは、パターンの最初や最後に.*を置く意味がないことも意味しますが、
            複雑なパターンの途中に置く意味はあるかもしれません。
            パターンが複数行に一致する場合、それらのすべての行が一致の一部となります。
            貪欲な量指定子を不必要に使用しないように注意してください。通常は、.*?のような非貪欲な量指定子を使用して、
            一致するコンテンツが多すぎないようにする方が良いです。

        ファイル選択ロジック:
            検索が実行されるファイルは、非常に柔軟に制限できます。
            `restrict_search_to_code_files`の使用は、コードシンボル（つまり、find_symbolのような
            シンボリックツールで操作できるシンボル）にのみ関心がある場合に便利です。
            また、検索を特定のファイルまたはディレクトリに制限したり、
            その上で特定のファイルを含めたり除外したりするためのglobパターンを提供することもできます。
            globは、プロジェクトルートからの相対ファイルパス（検索をさらに制限するために使用される
            `relative_path`パラメータではない）に対して照合されます。
            さまざまな制限を賢く組み合わせることで、非常に的を絞った検索を実行できます。


        :param substring_pattern: 検索する部分文字列パターンの正規表現
        :param context_lines_before: 各一致の前に含めるコンテキスト行の数
        :param context_lines_after: 各一致の後に含めるコンテキスト行の数
        :param paths_include_glob: 検索に含めるファイルを指定するオプションのglobパターン。
            プロジェクトルートからの相対ファイルパスに一致します（例: "*.py"、"src/**/*.ts"）。
            ディレクトリではなくファイルにのみ一致します。空のままにすると、無視されていないすべてのファイルが含まれます。
        :param paths_exclude_glob: 検索から除外するファイルを指定するオプションのglobパターン。
            プロジェクトルートからの相対ファイルパスに一致します（例: "*test*"、"**/*_generated.py"）。
            paths_include_globよりも優先されます。ディレクトリではなくファイルにのみ一致します。空のままにすると、ファイルは除外されません。
        :param relative_path: このパス（リポジトリルートからの相対パス）のサブパスのみが分析されます。単一の
            ファイルへのパスが渡された場合、そのファイルのみが検索されます。パスは存在する必要があります。存在しない場合は`FileNotFoundError`が発生します。
        :param max_answer_chars: 出力がこの文字数より長い場合、
            内容は返されません。
            -1は設定のデフォルト値が使用されることを意味します。
            タスクに必要なコンテンツを取得する他の方法が本当にない限り、調整しないでください。
            代わりに出力が長すぎる場合は、より厳しいクエリを作成する必要があります。
        :param restrict_search_to_code_files: 検索を、
            分析されたコードシンボルが見つかるファイルのみに制限するかどうか。それ以外の場合は、無視されていないすべてのファイルを検索します。
            検索がシンボリックツールで操作できるコードを発見することのみを目的としている場合は、これをTrueに設定します。
            たとえば、名前パターンからクラスまたはメソッドを見つける場合などです。
            htmlやyamlファイルなどの非コードファイルも検索したい場合は、Falseに設定する方が良い選択です。
            そのため、これがデフォルトです。
        :return: ファイルパスと一致した連続する行のリストのマッピング。
        """
        abs_path = os.path.join(self.get_project_root(), relative_path)
        if not os.path.exists(abs_path):
            raise FileNotFoundError(f"相対パス {relative_path} は存在しません。")

        if restrict_search_to_code_files:
            matches = self.project.search_source_files_for_pattern(
                pattern=substring_pattern,
                relative_path=relative_path,
                context_lines_before=context_lines_before,
                context_lines_after=context_lines_after,
                paths_include_glob=paths_include_glob.strip(),
                paths_exclude_glob=paths_exclude_glob.strip(),
            )
        else:
            if os.path.isfile(abs_path):
                rel_paths_to_search = [relative_path]
            else:
                dirs, rel_paths_to_search = scan_directory(
                    path=abs_path,
                    recursive=True,
                    is_ignored_dir=self.project.is_ignored_path,
                    is_ignored_file=self.project.is_ignored_path,
                    relative_to=self.get_project_root(),
                )
            # TODO (maybe): not super efficient to walk through the files again and filter if glob patterns are provided
            #   but it probably never matters and this version required no further refactoring
            matches = search_files(
                rel_paths_to_search,
                substring_pattern,
                root_path=self.get_project_root(),
                paths_include_glob=paths_include_glob,
                paths_exclude_glob=paths_exclude_glob,
            )
        # group matches by file
        file_to_matches: dict[str, list[str]] = defaultdict(list)
        for match in matches:
            assert match.source_file_path is not None
            file_to_matches[match.source_file_path].append(match.to_display_string())
        result = json.dumps(file_to_matches)
        return self._limit_length(result, max_answer_chars)
