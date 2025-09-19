# Serenaを使ったカスタムエージェント

リファレンス実装として、[Agno](https://docs.agno.com/introduction/playground)エージェントフレームワークとの統合を提供します。
Agnoはモデルに依存しないエージェントフレームワークで、Serenaを多数の基盤となるLLMを持つエージェント
（MCPテクノロジーとは無関係）に変えることができます。Agnoは最近、
MCPサーバーのサポートを標準で追加しましたが、私たちのAgno統合はこれに先立つものであり、
Serenaを任意のエージェントフレームワークに統合するのがいかに簡単かを示す良い例です。

仕組みは次のとおりです：

1. npxでagent-uiコードをダウンロードします
   ```shell
   npx create-agent-ui@latest
   ```
   または、手動でクローンします：
   ```shell
   git clone https://github.com/agno-agi/agent-ui.git
   cd agent-ui 
   pnpm install 
   pnpm dev
   ```

2. オプションの要件とともにserenaをインストールします：
   ```shell
   # all-extrasの代わりにagno,googleまたはagno,anthropicのみを選択することもできます
   uv pip install --all-extras -r pyproject.toml -e .
   ```
   
3. `.env.example`を`.env`にコピーし、使用するプロバイダーのAPIキーを
   入力します。

4. agnoエージェントアプリを起動します
   ```shell
   uv run python scripts/agno_agent.py
   ```
   デフォルトでは、スクリプトはClaudeをモデルとして使用しますが、Agnoがサポートする
   任意のモデルを選択できます（これは基本的に既存のどのモデルでもかまいません）。

5. 新しいターミナルで、agno UIを起動します
   ```shell
   cd agent-ui 
   pnpm dev
   ```
   UIを上記で起動したエージェントに接続し、チャットを開始します。
   MCPサーバーバージョンと同じツールを使用できます。


これは、最新のGeminiモデルでSerenaが小規模な分析タスクを実行する短いデモです：

https://github.com/user-attachments/assets/ccfcb968-277d-4ca9-af7f-b84578858c62


⚠️ 重要：MCPサーバーアプローチとは対照的に、Agno UIでのツール実行は
ユーザーの許可を求めません。シェルツールは任意のコード実行を実行できるため、特に重要です。
Claudeでのテストではこれに関する問題は一度も発生していませんが、
これを許可することは完全に安全ではない可能性があります。
Serenaプロジェクトの設定ファイル（`.yml`）で、セットアップ用に特定のツールを無効にすることを選択できます。


## その他のエージェントフレームワーク

Serenaを任意の
エージェントフレームワーク（[pydantic-ai](https://ai.pydantic.dev/)、[langgraph](https://langchain-ai.github.io/langgraph/tutorials/introduction/)など）に組み込むのは簡単なはずです。
通常、Agno用に[SerenaAgnoToolkit](/src/serena/agno.py)で行ったように、
選択したフレームワークのツール表現にSerenaのツール用のアダプターを作成するだけで済みます。
