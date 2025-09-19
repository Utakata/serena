import json

from serena.tools import Tool


class WriteMemoryTool(Tool):
    """
    名前付きメモリ（将来の参照用）をSerenaのプロジェクト固有のメモリストアに書き込みます。
    """

    def apply(self, memory_name: str, content: str, max_answer_chars: int = -1) -> str:
        """
        このプロジェクトに関する、将来のタスクに役立つ可能性のある情報をmd形式でメモリに書き込みます。
        メモリ名は意味のあるものにしてください。
        """
        if max_answer_chars == -1:
            max_answer_chars = self.agent.serena_config.default_max_tool_answer_chars
        if len(content) > max_answer_chars:
            raise ValueError(
                f"{memory_name} のコンテンツが長すぎます。最大長は {max_answer_chars} 文字です。" + "コンテンツを短くしてください。"
            )

        return self.memories_manager.save_memory(memory_name, content)


class ReadMemoryTool(Tool):
    """
    指定された名前のメモリをSerenaのプロジェクト固有のメモリストアから読み取ります。
    """

    def apply(self, memory_file_name: str, max_answer_chars: int = -1) -> str:
        """
        メモリファイルの内容を読み取ります。このツールは、情報が
        現在のタスクに関連している場合にのみ使用してください。メモリファイル名から
        情報が関連しているかどうかを推測できます。
        同じ会話で同じメモリファイルを複数回読まないでください。
        """
        return self.memories_manager.load_memory(memory_file_name)


class ListMemoriesTool(Tool):
    """
    Serenaのプロジェクト固有のメモリストアにあるメモリを一覧表示します。
    """

    def apply(self) -> str:
        """
        利用可能なメモリを一覧表示します。どのメモリも `read_memory` ツールを使用して読み取ることができます。
        """
        return json.dumps(self.memories_manager.list_memories())


class DeleteMemoryTool(Tool):
    """
    Serenaのプロジェクト固有のメモリストアからメモリを削除します。
    """

    def apply(self, memory_file_name: str) -> str:
        """
        メモリファイルを削除します。ユーザーが明示的に要求した場合にのみ実行してください。
        たとえば、メモリファイルから取得した情報がもはや正しくない、
        またはプロジェクトに無関係であるとユーザーが言った場合などです。
        """
        return self.memories_manager.delete_memory(memory_file_name)
