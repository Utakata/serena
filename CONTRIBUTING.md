# Serenaへの貢献

Serenaは活発に開発中です。私たちは、Serenaに何ができるのか、そしてどこに限界があるのかを発見している最中です。

新しいissue、機能リクエスト、拡張機能を開いて、あなたの学びを自由に共有してください。

## 開発環境のセットアップ

`uv`によるローカルセットアップ、またはdockerインタプリタベースのセットアップが可能です。
リポジトリは、GitHub Codespace内でシームレスに動作するようにも設定されています。さまざまなセットアップシナリオの手順については、以下を参照してください。

セットアップの方法に関係なく、仮想環境は`uv`を介して作成およびアクティブ化でき（下記参照）、フォーマット、テスト、ドキュメント作成などのさまざまなタスクは`poe`を使用して実行できます。例えば、`poe format`はノートブックを含むコードをフォーマットします。`poe`を実行するだけで、利用可能なコマンドが表示されます。

### Python (uv) セットアップ

必要な仮想環境は、次のようにインストールできます。

1. 新しい仮想環境を作成します: `uv venv`
2. 環境をアクティブにします:
    * Linux/Unix/macOSまたはWindowsのGit Bashの場合: `source .venv/bin/activate`
    * Git Bash以外のWindowsの場合: `.venv\Scripts\activate.bat` (cmd/ps) または `source .venv\Scripts\activate` (git-bash)
3. 必要なすべての追加パッケージをインストールします: `uv pip install --all-extras -r pyproject.toml -e .`

## ツールをローカルで実行する

Serenaのツール（そして実際にはすべてのSerenaのコード）は、LLMなしで、またMCPの仕様なしで実行できます（ただし、必要に応じてmcpインスペクタを使用できます）。

ツールを実行するためのサンプルスクリプトは[scripts/demo_run_tools.py](scripts/demo_run_tools.py)にあります。

## 新しいサポート言語の追加

対応する[メモリ](.serena/memories/adding_new_language_support_guide.md)を参照してください。