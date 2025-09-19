"""
Tools supporting the execution of (external) commands
"""

from serena.tools import Tool, ToolMarkerCanEdit
from serena.util.shell import execute_shell_command


class ExecuteShellCommandTool(Tool, ToolMarkerCanEdit):
    """
    シェルコマンドを実行します。
    """

    def apply(
        self,
        command: str,
        cwd: str | None = None,
        capture_stderr: bool = True,
        max_answer_chars: int = -1,
    ) -> str:
        """
        シェルコマンドを実行し、その出力を返します。推奨コマンドに関するメモリがある場合は、まずそれを読んでください。
        `rm -rf /`などの安全でないシェルコマンドは絶対に実行しないでください！

        :param command: 実行するシェルコマンド
        :param cwd: コマンドを実行する作業ディレクトリ。Noneの場合、プロジェクトルートが使用されます。
        :param capture_stderr: stderr出力をキャプチャして返すかどうか
        :param max_answer_chars: 出力がこの文字数より長い場合、
            内容は返されません。-1はデフォルト値を使用することを意味し、タスクに必要なコンテンツを
            取得する他の方法がない限り調整しないでください。
        :return: コマンドのstdoutとオプションでstderr出力を含むJSONオブジェクト
        """
        _cwd = cwd or self.get_project_root()
        result = execute_shell_command(command, cwd=_cwd, capture_stderr=capture_stderr)
        result = result.json()
        return self._limit_length(result, max_answer_chars)
