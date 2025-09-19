"""
Language server-related tools
"""

import dataclasses
import json
import os
from collections.abc import Sequence
from copy import copy
from typing import Any

from serena.tools import (
    SUCCESS_RESULT,
    Tool,
    ToolMarkerSymbolicEdit,
    ToolMarkerSymbolicRead,
)
from serena.tools.tools_base import ToolMarkerOptional
from solidlsp.ls_types import SymbolKind


def _sanitize_symbol_dict(symbol_dict: dict[str, Any]) -> dict[str, Any]:
    """
    Sanitize a symbol dictionary inplace by removing unnecessary information.
    """
    # We replace the location entry, which repeats line information already included in body_location
    # and has unnecessary information on column, by just the relative path.
    symbol_dict = copy(symbol_dict)
    s_relative_path = symbol_dict.get("location", {}).get("relative_path")
    if s_relative_path is not None:
        symbol_dict["relative_path"] = s_relative_path
    symbol_dict.pop("location", None)
    # also remove name, name_path should be enough
    symbol_dict.pop("name")
    return symbol_dict


class RestartLanguageServerTool(Tool, ToolMarkerOptional):
    """言語サーバーを再起動します。Serenaを介さない編集が行われた場合に必要になることがあります。"""

    def apply(self) -> str:
        """このツールは、ユーザーからの明示的な要求または確認後にのみ使用してください。
        言語サーバーがハングした場合に再起動する必要がある場合があります。
        """
        self.agent.reset_language_server()
        return SUCCESS_RESULT


class GetSymbolsOverviewTool(Tool, ToolMarkerSymbolicRead):
    """
    指定されたファイルで定義されているトップレベルのシンボルの概要を取得します。
    """

    def apply(self, relative_path: str, max_answer_chars: int = -1) -> str:
        """
        このツールを使用して、ファイル内のコードシンボルの概要を把握します。
        探しているものが既にわかっている場合を除き、新しいファイルを理解したい場合に最初に呼び出すべきツールです。

        :param relative_path: 概要を取得するファイルの相対パス
        :param max_answer_chars: 概要がこの文字数より長い場合、
            内容は返されません。-1は設定のデフォルト値が使用されることを意味します。
            タスクに必要なコンテンツを取得する他の方法が本当にない限り、調整しないでください。
        :return: ファイル内のトップレベルシンボルに関する情報を含むJSONオブジェクト
        """
        symbol_retriever = self.create_language_server_symbol_retriever()
        file_path = os.path.join(self.project.project_root, relative_path)

        # The symbol overview is capable of working with both files and directories,
        # but we want to ensure that the user provides a file path.
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File or directory {relative_path} does not exist in the project.")
        if os.path.isdir(file_path):
            raise ValueError(f"Expected a file path, but got a directory path: {relative_path}. ")
        result = symbol_retriever.get_symbol_overview(relative_path)[relative_path]
        result_json_str = json.dumps([dataclasses.asdict(i) for i in result])
        return self._limit_length(result_json_str, max_answer_chars)


class FindSymbolTool(Tool, ToolMarkerSymbolicRead):
    """
    指定された名前/部分文字列を持つシンボルを（オプションで型でフィルタリングして）グローバル（またはローカル）に検索します。
    """

    def apply(
        self,
        name_path: str,
        depth: int = 0,
        relative_path: str = "",
        include_body: bool = False,
        include_kinds: list[int] = [],  # noqa: B006
        exclude_kinds: list[int] = [],  # noqa: B006
        substring_matching: bool = False,
        max_answer_chars: int = -1,
    ) -> str:
        """
        指定された`name_path`に基づいて、すべてのシンボル/コードエンティティ（クラス、メソッドなど）に関する情報を取得します。
        `name_path`は、単一ファイル内のシンボルツリー内でのシンボルのパスのパターンを表します。
        返されたシンボルの場所は、編集やさらなるクエリに使用できます。
        子（クラスのメソッドなど）を取得するには、`depth > 0`を指定します。

        マッチング動作は`name_path`の構造によって決まります。`name_path`は
        単純な名前（例: "method"）または "class/method"（相対名パス）や
        "/class/method"（絶対名パス）のような名前パスのいずれかです。名前パスはファイルシステム内のパスではなく、
        **単一ファイル内**のシンボルツリー内のパスであることに注意してください。したがって、ファイル名やディレクトリ名を
        `name_path`に含めるべきではありません。検索を単一のファイルまたはディレクトリに制限するには、
        代わりに`within_relative_path`パラメータを使用する必要があります。取得されたシンボルの`name_path`属性は
        常にシンボル名で構成され、ファイル名やディレクトリ名は含まれません。

        名前パスのマッチング動作の主な側面:
        - `name_path`の末尾のスラッシュは役割を果たさず、無視されます。
        - 取得されたシンボルの名前は、`name_path`の最後のセグメントと（完全にまたは部分文字列として）一致し、
          他のセグメントは、目的の祖先のシーケンスを持つシンボルに検索を制限します。
        - `name_path`に開始または中間のスラッシュがない場合、
          祖先シンボルに制限はありません。たとえば、`method`を渡すと、
          `method`、`class/method`、`class/nested_class/method`などの名前パスを持つシンボルと一致します。
        - `name_path`に`/`が含まれているが、`/`で始まっていない場合、マッチングは
          `name_path`の最後のセグメントと同じ祖先を持つシンボルに制限されます。たとえば、`class/method`を渡すと、
          `class/method`および`nested_class/class/method`と一致しますが、`method`とは一致しません。
        - `name_path`が`/`で始まる場合、絶対名パスパターンとして扱われます。つまり、
          その最初のセグメントはシンボルの名前パスの最初のセグメントと一致する必要があります。
          たとえば、`/class`を渡すと、`class`のようなトップレベルのシンボルとのみ一致し、`nested_class/class`とは一致しません。
          `/class/method`を渡すと、`class/method`と一致しますが、`nested_class/class/method`や`method`とは一致しません。


        :param name_path: 検索する名前パスパターン。詳細については上記を参照してください。
        :param depth: 子孫を取得する深さ（例: クラスのメソッド/属性の場合は1）。
        :param relative_path: オプション。検索をこのファイルまたはディレクトリに制限します。Noneの場合、コードベース全体を検索します。
            ディレクトリが渡された場合、検索はそのディレクトリ内のファイルに制限されます。
            ファイルが渡された場合、検索はそのファイルに制限されます。
            コードベースに関する知識がある場合は、このパラメータを使用すると、
            検索が大幅に高速化され、結果の数も減少するため、使用する必要があります。
        :param include_body: Trueの場合、シンボルのソースコードを含めます。賢明に使用してください。
        :param include_kinds: オプション。含めるLSPシンボルの種類の整数のリスト。（例: クラスは5、関数は12）。
            有効な種類: 1=file, 2=module, 3=namespace, 4=package, 5=class, 6=method, 7=property, 8=field, 9=constructor, 10=enum,
            11=interface, 12=function, 13=variable, 14=constant, 15=string, 16=number, 17=boolean, 18=array, 19=object,
            20=key, 21=null, 22=enum member, 23=struct, 24=event, 25=operator, 26=type parameter.
            指定しない場合、すべての種類が含まれます。
        :param exclude_kinds: オプション。除外するLSPシンボルの種類の整数のリスト。`include_kinds`よりも優先されます。
            指定しない場合、種類は除外されません。
        :param substring_matching: Trueの場合、`name`の最後のセグメントに部分文字列マッチングを使用します。
        :param max_answer_chars: JSON結果の最大文字数。超えた場合、コンテンツは返されません。
            -1は設定のデフォルト値が使用されることを意味します。
        :return: 名前に一致するシンボル（場所付き）のリスト。
        """
        parsed_include_kinds: Sequence[SymbolKind] | None = [SymbolKind(k) for k in include_kinds] if include_kinds else None
        parsed_exclude_kinds: Sequence[SymbolKind] | None = [SymbolKind(k) for k in exclude_kinds] if exclude_kinds else None
        symbol_retriever = self.create_language_server_symbol_retriever()
        symbols = symbol_retriever.find_by_name(
            name_path,
            include_body=include_body,
            include_kinds=parsed_include_kinds,
            exclude_kinds=parsed_exclude_kinds,
            substring_matching=substring_matching,
            within_relative_path=relative_path,
        )
        symbol_dicts = [_sanitize_symbol_dict(s.to_dict(kind=True, location=True, depth=depth, include_body=include_body)) for s in symbols]
        result = json.dumps(symbol_dicts)
        return self._limit_length(result, max_answer_chars)


class FindReferencingSymbolsTool(Tool, ToolMarkerSymbolicRead):
    """
    指定された場所のシンボルを参照するシンボルを（オプションで型でフィルタリングして）検索します。
    """

    def apply(
        self,
        name_path: str,
        relative_path: str,
        include_kinds: list[int] = [],  # noqa: B006
        exclude_kinds: list[int] = [],  # noqa: B006
        max_answer_chars: int = -1,
    ) -> str:
        """
        指定された`name_path`のシンボルへの参照を検索します。結果には、参照しているシンボルに関するメタデータと、
        参照周辺の短いコードスニペットが含まれます。

        :param name_path: 参照を検索するシンボルを見つけるためのもので、`find_symbol`ツールと同じロジックです。
        :param relative_path: 参照を検索するシンボルを含むファイルへの相対パス。
            ここではディレクトリを渡すことはできず、ファイルを渡す必要があることに注意してください。
        :param include_kinds: `find_symbol`ツールと同じです。
        :param exclude_kinds: `find_symbol`ツールと同じです。
        :param max_answer_chars: `find_symbol`ツールと同じです。
        :return: 要求されたシンボルを参照しているシンボルを持つJSONオブジェクトのリスト
        """
        include_body = False  # It is probably never a good idea to include the body of the referencing symbols
        parsed_include_kinds: Sequence[SymbolKind] | None = [SymbolKind(k) for k in include_kinds] if include_kinds else None
        parsed_exclude_kinds: Sequence[SymbolKind] | None = [SymbolKind(k) for k in exclude_kinds] if exclude_kinds else None
        symbol_retriever = self.create_language_server_symbol_retriever()
        references_in_symbols = symbol_retriever.find_referencing_symbols(
            name_path,
            relative_file_path=relative_path,
            include_body=include_body,
            include_kinds=parsed_include_kinds,
            exclude_kinds=parsed_exclude_kinds,
        )
        reference_dicts = []
        for ref in references_in_symbols:
            ref_dict = ref.symbol.to_dict(kind=True, location=True, depth=0, include_body=include_body)
            ref_dict = _sanitize_symbol_dict(ref_dict)
            if not include_body:
                ref_relative_path = ref.symbol.location.relative_path
                assert ref_relative_path is not None, f"Referencing symbol {ref.symbol.name} has no relative path, this is likely a bug."
                content_around_ref = self.project.retrieve_content_around_line(
                    relative_file_path=ref_relative_path, line=ref.line, context_lines_before=1, context_lines_after=1
                )
                ref_dict["content_around_reference"] = content_around_ref.to_display_string()
            reference_dicts.append(ref_dict)
        result = json.dumps(reference_dicts)
        return self._limit_length(result, max_answer_chars)


class ReplaceSymbolBodyTool(Tool, ToolMarkerSymbolicEdit):
    """
    シンボルの完全な定義を置き換えます。
    """

    def apply(
        self,
        name_path: str,
        relative_path: str,
        body: str,
    ) -> str:
        r"""
        指定された`name_path`を持つシンボルの本体を置き換えます。

        :param name_path: 置換するシンボルを見つけるためのもので、`find_symbol`ツールと同じロジックです。
        :param relative_path: シンボルを含むファイルへの相対パス
        :param body: 新しいシンボルの本体。重要：シンボルの定義から直接開始し、
            最初の行には先頭のインデントを付けないでください（ただし、残りの本体はコンテキストに従ってインデントしてください）。
        """
        code_editor = self.create_code_editor()
        code_editor.replace_body(
            name_path,
            relative_file_path=relative_path,
            body=body,
        )
        return SUCCESS_RESULT


class InsertAfterSymbolTool(Tool, ToolMarkerSymbolicEdit):
    """
    指定されたシンボルの定義の末尾にコンテンツを挿入します。
    """

    def apply(
        self,
        name_path: str,
        relative_path: str,
        body: str,
    ) -> str:
        """
        指定されたシンボルの定義の末尾に、指定された本体/コンテンツを挿入します（シンボルの場所を介して）。
        典型的な使用例は、新しいクラス、関数、メソッド、フィールド、または変数割り当てを挿入することです。

        :param name_path: コンテンツを挿入するシンボルの名前パス（`find_symbol`ツールの定義が適用されます）
        :param relative_path: シンボルを含むファイルへの相対パス
        :param body: 挿入する本体/コンテンツ。挿入されたコードは、
            シンボルの後の次の行から開始する必要があります。
        """
        code_editor = self.create_code_editor()
        code_editor.insert_after_symbol(name_path, relative_file_path=relative_path, body=body)
        return SUCCESS_RESULT


class InsertBeforeSymbolTool(Tool, ToolMarkerSymbolicEdit):
    """
    指定されたシンボルの定義の先頭にコンテンツを挿入します。
    """

    def apply(
        self,
        name_path: str,
        relative_path: str,
        body: str,
    ) -> str:
        """
        指定されたシンボルの定義の先頭に、指定されたコンテンツを挿入します（シンボルの場所を介して）。
        典型的な使用例は、新しいクラス、関数、メソッド、フィールド、または変数割り当てを挿入することです。または
        ファイル内の最初のシンボルの前に新しいインポートステートメントを挿入します。

        :param name_path: コンテンツを挿入する前のシンボルの名前パス（`find_symbol`ツールの定義が適用されます）
        :param relative_path: シンボルを含むファイルへの相対パス
        :param body: 参照されるシンボルが定義されている行の前に挿入される本体/コンテンツ
        """
        code_editor = self.create_code_editor()
        code_editor.insert_before_symbol(name_path, relative_file_path=relative_path, body=body)
        return SUCCESS_RESULT
