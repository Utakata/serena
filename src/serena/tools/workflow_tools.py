"""
Tools supporting the general workflow of the agent
"""

import json
import platform

from serena.tools import Tool, ToolMarkerDoesNotRequireActiveProject, ToolMarkerOptional


class CheckOnboardingPerformedTool(Tool):
    """
    プロジェクトのオンボーディングが既に実行されたかどうかを確認します。
    """

    def apply(self) -> str:
        """
        プロジェクトのオンボーディングが既に実行されたかどうかを確認します。
        実際にプロジェクトで作業を始める前/プロジェクトをアクティブ化した後、
        ただし、初期指示ツールを呼び出した後には、必ずこのツールを呼び出す必要があります。
        """
        from .memory_tools import ListMemoriesTool

        list_memories_tool = self.agent.get_tool(ListMemoriesTool)
        memories = json.loads(list_memories_tool.apply())
        if len(memories) == 0:
            return (
                "オンボーディングはまだ実行されていません（利用可能なメモリはありません）。"
                + "タスクを進める前に `onboarding` ツールを呼び出してオンボーディングを実行する必要があります。"
            )
        else:
            return f"""オンボーディングは既に実行されています。以下は利用可能なメモリのリストです。
            すぐに読まず、それらが存在することだけを覚えておき、現在のタスクに必要であれば
            後で読むことができます。
            一部のメモリは以前の会話に基づいている場合があり、その他は現在のプロジェクトの一般的なものである場合があります。
            メモリの名前に基づいて、どちらが必要かを判断できるはずです。
            
            {memories}"""


class OnboardingTool(Tool):
    """
    オンボーディング（プロジェクト構造と、テストやビルドなどの基本的なタスクの特定）を実行します。
    """

    def apply(self) -> str:
        """
        オンボーディングがまだ実行されていない場合は、このツールを呼び出してください。
        このツールは、会話ごとに最大1回呼び出します。

        :return: オンボーディング情報の作成方法に関する指示
        """
        system = platform.system()
        return self.prompt_factory.create_onboarding_prompt(system=system)


class ThinkAboutCollectedInformationTool(Tool):
    """
    収集した情報の完全性について考えるための思考ツール。
    """

    def apply(self) -> str:
        """
        収集した情報と、それが十分で関連性があるかどうかを考えます。
        このツールは、find_symbol、find_referencing_symbols、search_files_for_pattern、read_fileなどの
        自明でない一連の検索手順を完了した後に、常に呼び出す必要があります。
        """
        return self.prompt_factory.create_think_about_collected_information()


class ThinkAboutTaskAdherenceTool(Tool):
    """
    エージェントが現在のタスクを順調に進めているかどうかを判断するための思考ツール。
    """

    def apply(self) -> str:
        """
        現在のタスクについて考え、まだ順調に進んでいるかどうかを判断します。
        特に、会話がしばらく続いていて、多くのやり取りがあった場合に重要です。

        このツールは、コードを挿入、置換、または削除する前に、常に呼び出す必要があります。
        """
        return self.prompt_factory.create_think_about_task_adherence()


class ThinkAboutWhetherYouAreDoneTool(Tool):
    """
    タスクが本当に完了したかどうかを判断するための思考ツール。
    """

    def apply(self) -> str:
        """
        ユーザーが要求したことが完了したと感じたときはいつでも、このツールを呼び出すことが重要です。
        """
        return self.prompt_factory.create_think_about_whether_you_are_done()


class SummarizeChangesTool(Tool, ToolMarkerOptional):
    """
    コードベースに加えられた変更を要約するための指示を提供します。
    """

    def apply(self) -> str:
        """
        コードベースに加えた変更を要約します。
        このツールは、自明でないコーディングタスクを完全に完了した後に常に呼び出す必要がありますが、
        think_about_whether_you_are_doneの呼び出し後にのみ呼び出してください。
        """
        return self.prompt_factory.create_summarize_changes()


class PrepareForNewConversationTool(Tool):
    """
    新しい会話の準備（必要なコンテキストで続行するため）の手順を提供します。
    """

    def apply(self) -> str:
        """
        新しい会話の準備のための指示。このツールは、ユーザーからの明示的な要求があった場合にのみ呼び出す必要があります。
        """
        return self.prompt_factory.create_prepare_for_new_conversation()


class InitialInstructionsTool(Tool, ToolMarkerDoesNotRequireActiveProject, ToolMarkerOptional):
    """
    現在のプロジェクトの初期指示を取得します。
    システムプロンプトを設定できない設定（例：Claude Desktopのように制御できないクライアント）でのみ使用する必要があります。
    """

    def apply(self) -> str:
        """
        現在のコーディングプロジェクトの初期指示を取得します。
        システムプロンプトでSerenaのツールの使用方法に関する指示を受け取っていない場合は、
        プログラミングタスクで作業を開始する前（他のツールを使用する場合を含む）に必ずこのツールを呼び出す必要があります。
        唯一の例外は、`activate_project`を呼び出すように求められた場合で、その場合は先に呼び出す必要があります。
        """
        return self.agent.create_system_prompt()
