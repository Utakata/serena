# MCPインストール手順

このドキュメントは、主にClineなどのAIアシスタントが
フリーフォームの指示に基づいて自動インストールを試みるための手順として使用されます。

0. `uv`がインストールされていることを確認してください。インストールされていない場合は、`curl -LsSf https://astral.sh/uv/install.sh | sh`（macOS、Linux）または
   `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`（Windows）を使用してインストールします。`uv`実行可能ファイルへのパスを見つけてください。
   後で必要になります。
1. `git clone git@github.com:oraios/serena.git`でリポジトリをクローンし、そのディレクトリに移動します（例：`cd serena`）
2. `serena_config.yml`が存在するかどうかを確認します。存在しない場合は、`cp serena_config.template.yml serena_config.yml`で作成します。設定ファイル内の指示を読んでください。
3. 設定ファイルで、プロジェクトへのパスが追加されているかどうかを確認します。追加されていない場合は、`projects`セクションに追加します。
4. プロジェクトで、必要に応じて`.serena`を作成し、そこに`project.yml`が存在するかどうかを確認します。
5. `project.yml`が見つからない場合は、`cp /path/to/serena/myproject.template.yml /path/to/your/project/.serena/project.yml`を使用して作成します。
6. `project.yml`の指示を読みます。`project.yml`に正しいプロジェクト言語が設定されていることを確認してください。
   そこにある`project_root`エントリを削除します。
7. 最後に、Serena MCPサーバーの設定を次のように追加します：

```json
   {
       "mcpServers": {
            ...
           "serena": {
               "command": "/abs/path/to/uv",
               "args": ["run", "--directory", "/abs/path/to/serena", "serena-mcp-server", "/path/to/your/project/.serena/project.yml"]
           }
       }
   }

```
