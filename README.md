<p align="center" style="text-align:center">
  <img src="resources/serena-logo.svg#gh-light-mode-only" style="width:500px">
  <img src="resources/serena-logo-dark-mode.svg#gh-dark-mode-only" style="width:500px">
</p>

* :rocket: Serenaは、LLMを**あなたのコードベースで直接**動作するフル機能のエージェントに変えることができる、強力な**コーディングエージェントツールキット**です。
  他の多くのツールとは異なり、特定のLLM、フレームワーク、インターフェースに縛られていないため、さまざまな方法で簡単に使用できます。
* :wrench: Serenaは、IDEの能力に似た、不可欠な**セマンティックコード検索・編集ツール**を提供します。シンボルレベルでコードエンティティを抽出し、関係構造を活用します。既存のコーディングエージェントと組み合わせることで、これらのツールは（トークン）効率を大幅に向上させます。
* :free: Serenaは**無料でオープンソース**であり、すでにお持ちのLLMの能力を無料で強化します。

Serenaは、あなたのLLM/コーディングエージェントにIDEのようなツールを提供すると考えることができます。これがあれば、エージェントはもはやファイル全体を読んだり、grepのような検索や文字列置換を行って適切なコードを見つけて編集したりする必要はありません。代わりに、`find_symbol`、`find_referencing_symbols`、`insert_after_symbol`のようなコード中心のツールを使用できます。

<p align="center">
  <em>Serenaは活発に開発中です！最新のアップデート、今後の機能、そして学んだ教訓をご覧になり、常に最新情報を入手してください。</em>
</p>

<p align="center">
  <a href="CHANGELOG.md">
    <img src="https://img.shields.io/badge/Updates-1e293b?style=flat&logo=rss&logoColor=white&labelColor=1e293b" alt="Changelog" />
  </a>
  <a href="roadmap.md">
    <img src="https://img.shields.io/badge/Roadmap-14532d?style=flat&logo=target&logoColor=white&labelColor=14532d" alt="Roadmap" />
  </a>
  <a href="lessons_learned.md">
    <img src="https://img.shields.io/badge/Lessons-Learned-7c4700?style=flat&logo=readthedocs&logoColor=white&labelColor=7c4700" alt="Lessons Learned" />
  </a>
</p>

### LLMインテグレーション

Serenaはコーディングワークフローに必要な[ツール](#list-of-tools)を提供しますが、実際の作業を行い、ツールの使用を調整するにはLLMが必要です。

例えば、[一行のシェルコマンド](#claude-code)で**Claude Codeのパフォーマンスを大幅に向上**させることができます。

一般的に、Serenaはいくつかの方法でLLMと統合できます：

* **モデルコンテキストプロトコル（MCP）**を使用する。
  SerenaはMCPサーバーを提供し、以下と統合します：
    * Claude CodeおよびClaude Desktop
    * Codex、Gemini-CLI、Qwen3-Coder、rovodev、OpenHands CLIなどのターミナルベースのクライアント
    * VSCode、Cursor、IntelliJなどのIDE
    * ClineやRoo Codeなどの拡張機能
    * [OpenWebUI](https://docs.openwebui.com/openapi-servers/mcp)、[Jan](https://jan.ai/docs/mcp-examples/browser/browserbase#enable-mcp)、[Agno](https://docs.agno.com/introduction/playground)などのローカルクライアント
* [mcpoを使用してChatGPT](docs/serena_on_chatgpt.md)や、MCPをサポートしていないがOpenAPI経由でのツール呼び出しをサポートしている他のクライアントに接続する。
* [こちら](docs/custom_agent.md)で示されているように、Serenaのツールをお好みのエージェントフレームワークに組み込む。
  Serenaのツール実装はフレームワーク固有のコードから切り離されているため、どんなエージェントフレームワークにも簡単に適応できます。

### Serenaの動作例

#### デモンストレーション1：Claude Codeでの効率的な操作

Claude Code内でSerenaが効率的にコードを取得・編集し、トークンと時間を節約するデモンストレーションです。効率的な操作はコスト削減に役立つだけでなく、生成されるコードの品質を全体的に向上させます。この効果は非常に小規模なプロジェクトではそれほど顕著ではないかもしれませんが、大規模なプロジェクトではしばしば極めて重要になります。

https://github.com/user-attachments/assets/ab78ebe0-f77d-43cc-879a-cc399efefd87

#### デモンストレーション2：Claude DesktopでのSerena

Claude Desktopを使用して、Serenaが自身のために小さな機能（より良いログGUI）を実装するデモンストレーションです。
SerenaのツールがClaudeに適切なシンボルを見つけて編集させる様子に注目してください。

https://github.com/user-attachments/assets/6eaa9aa1-610d-4723-a2d6-bf1e487ba753

### プログラミング言語サポートとセマンティック分析能力

Serenaのセマンティックコード分析能力は、広く実装されている
言語サーバープロトコル（LSP）を使用した**言語サーバー**に基づいています。LSPは、コードのシンボリックな理解に基づいた、多機能なコードクエリ
および編集機能のセットを提供します。
これらの能力を備えたSerenaは、熟練した開発者が
IDEの能力を駆使するのと同じように、コードを発見し編集します。
Serenaは、非常に大規模で複雑なプロジェクトでも、効率的に適切なコンテキストを見つけ、正しいことを行うことができます！そのため、無料でオープンソースであるだけでなく、しばしばプレミアム料金を請求する既存のソリューションよりも優れた結果を達成します。

言語サーバーは、幅広いプログラミング言語をサポートしています。
Serenaでは、以下の言語をすぐに使用できるように直接サポートしています：

  * Python
  * TypeScript/Javascript
  * PHP（Intelephense LSPを使用。プレミアム機能を利用するには`INTELEPHENSE_LICENSE_KEY`環境変数を設定）
  * Go（goplsのインストールが必要）
  * R（`languageserver` Rパッケージのインストールが必要）
  * Rust（[rustup](https://rustup.rs/)が必要。ツールチェーンのrust-analyzerを使用）
  * C/C++（リファレンスの検索で問題が発生する可能性があります。現在対応中です）
  * Zig（ZLS - Zig Language Serverのインストールが必要）
  * C#
  * Ruby（デフォルトでは[ruby-lsp](https://github.com/Shopify/ruby-lsp)を使用。以前のsolargraphベースの実装を使用するには`ruby_solargraph`を言語として指定）
  * Swift
  * Kotlin（プレアルファ版の[公式kotlin LS](https://github.com/Kotlin/kotlin-lsp)を使用。問題が発生する可能性があります）
  * Java（_注意_：起動が遅く、特に初回起動は遅いです。macOSおよびLinuxでのJavaに問題がある可能性があり、現在対応中です。）
  * Clojure
  * Dart
  * Bash
  * Lua（lua-language-serverがインストールされていない場合、自動的にダウンロード）
  * Nix（nixdのインストールが必要）
  * Elixir（NextLSとElixirのインストールが必要。**Windowsは非対応**）
  * Erlang（beamと[erlang_ls](https://github.com/erlang-ls/erlang_ls)のインストールが必要。実験的で、遅いまたはハングする可能性あり）
  * AL

さらなる言語のサポートは、新しい言語サーバー実装のための浅いアダプターを提供することで簡単に追加できます。
詳細はSerenaの[関連メモリ](.serena/memories/adding_new_language_support_guide.md)を参照してください。

### コミュニティからのフィードバック

ほとんどのユーザーは、非常に高性能なエージェント（Claude Codeなど）内で使用した場合でも、Serenaがコーディングエージェントの結果に強いプラスの効果をもたらすと報告しています。Serenaはしばしば[ゲームチェンジャー](https://www.reddit.com/r/ClaudeAI/comments/1lfsdll/try_out_serena_mcp_thank_me_later/)と評され、絶大な[生産性向上](https://www.reddit.com/r/ClaudeCode/comments/1mguoia/absolutely_insane_improvement_of_claude_code)をもたらします。

Serenaは、複雑なコードベースのナビゲーションと操作に優れており、大規模で強く構造化されたコードベースが存在する場合に、正確なコードの取得と編集をサポートするツールを提供します。
しかし、ごくわずかな/小さなファイルのみを扱うタスクでは、既存のコーディングエージェントに加えてSerenaを使用するメリットはあまりないかもしれません。
特に、コードをゼロから書く場合、Serenaが単純なファイルベースのアプローチよりも優雅に処理するような複雑な構造はまだ作成されていないため、Serenaは当初あまり価値を提供しません。

いくつかのビデオやブログ記事でSerenaが取り上げられています：

* YouTube:
    * [AI Labs](https://www.youtube.com/watch?v=wYWyJNs1HVk&t=1s)
    * [Yo Van Eyck](https://www.youtube.com/watch?v=UqfxuQKuMo8&t=45s)
    * [JeredBlu](https://www.youtube.com/watch?v=fzPnM3ySmjE&t=32s)

* ブログ記事:
    * [Serena's Design Principles](https://medium.com/@souradip1000/deconstructing-serenas-mcp-powered-semantic-code-understanding-architecture-75802515d116)
    * [Serena with Claude Code (日本語)](https://blog.lai.so/serena/)
    * [Turning Claude Code into a Development Powerhouse](https://robertmarshall.dev/blog/turning-claude-code-into-a-development-powerhouse/)

## 目次

<!-- Created with markdown-toc -i README.md -->
<!-- npm install -g markdown-toc でインストール -->

<!-- toc -->

- [クイックスタート](#クイックスタート)
  * [Serena MCPサーバーの実行](#serena-mcpサーバーの実行)
    + [使用方法](#使用方法)
      - [uvxの使用](#uvxの使用)
        * [ローカルインストール](#ローカルインストール)
      - [Dockerの使用（実験的）](#dockerの使用実験的)
    + [SSEモード](#sseモード)
    + [コマンドライン引数](#コマンドライン引数)
  * [設定](#設定)
  * [プロジェクトのアクティベーションとインデックス作成](#プロジェクトのアクティベーションとインデックス作成)
  * [Claude Code](#claude-code)
  * [Codex](#codex)
  * [その他のターミナルベースのクライアント](#その他のターミナルベースのクライアント)
  * [Claude Desktop](#claude-desktop)
  * [MCPコーディングクライアント（Cline, Roo-Code, Cursor, Windsurfなど）](#mcpコーディングクライアントcline-roo-code-cursor-windsurfなど)
  * [ローカルGUIとフレームワーク](#ローカルguiとフレームワーク)
- [詳細な使用方法と推奨事項](#詳細な使用方法と推奨事項)
  * [ツール実行](#ツール実行)
    + [シェル実行と編集ツール](#シェル実行と編集ツール)
  * [モードとコンテキスト](#モードとコンテキスト)
    + [コンテキスト](#コンテキスト)
    + [モード](#モード)
    + [カスタマイズ](#カスタマイズ)
  * [オンボーディングとメモリ](#オンボーディングとメモリ)
  * [プロジェクトの準備](#プロジェクトの準備)
    + [コードベースの構造化](#コードベースの構造化)
    + [クリーンな状態から始める](#クリーンな状態から始める)
    + [ロギング、リンティング、自動テスト](#ロギングリンティング自動テスト)
  * [プロンプト戦略](#プロンプト戦略)
  * [コード編集における潜在的な問題](#コード編集における潜在的な問題)
  * [コンテキスト不足](#コンテキスト不足)
  * [他のMCPサーバーとの組み合わせ](#他のmcpサーバーとの組み合わせ)
  * [Serenaのログ：ダッシュボードとGUIツール](#serenaのログダッシュボードとguiツール)
  * [トラブルシューティング](#トラブルシューティング)
- [他のコーディングエージェントとの比較](#他のコーディングエージェントとの比較)
  * [サブスクリプションベースのコーディングエージェント](#サブスクリプションベースのコーディングエージェント)
  * [APIベースのコーディングエージェント](#apiベースのコーディングエージェント)
  * [その他のMCPベースのコーディングエージェント](#その他のmcpベースのコーディングエージェント)
- [謝辞](#謝辞)
- [Serenaのカスタマイズと拡張](#serenaのカスタマイズと拡張)
- [ツール一覧](#ツール一覧)

<!-- tocstop -->

## クイックスタート

Serenaはさまざまな方法で使用できます。以下に、いくつかの統合方法についての説明を示します。

* Claudeでのコーディングには、[Claude Code](#claude-code)または[Claude Desktop](#claude-desktop)を介してSerenaを使用することをお勧めします。また、他のほとんどの[ターミナルベースのクライアント](#その他のターミナルベースのクライアント)でもSerenaを使用できます。
* IDE外でのGUI体験を希望する場合は、MCPサーバーをサポートする多くの[ローカルGUI](#ローカルguiとフレームワーク)のいずれかを使用できます。
  また、[mcpo](docs/serena_on_chatgpt.md)を使用してSerenaを多くのWebクライアント（ChatGPTを含む）に接続することもできます。
* IDEに統合されたSerenaを使用したい場合は、[他のMCPクライアント](#mcpコーディングクライアントcline-roo-code-cursor-windsurfなど)に関するセクションを参照してください。
* Serenaをライブラリとして使用して、独自のアプリケーションを構築することができます。公開APIは安定させるように努めていますが、破壊的変更が予想されるため、Serenaを依存関係として使用する場合は固定バージョンにピン留めする必要があります。

Serenaは`uv`によって管理されているため、[インストール](https://docs.astral.sh/uv/getting-started/installation/)が必要です。

### Serena MCPサーバーの実行

MCPサーバーを実行するにはいくつかのオプションがあり、以下のサブセクションで説明します。

#### 使用方法

一般的な使用法では、クライアント（Claude Code、Claude Desktopなど）が
MCPサーバーをサブプロセスとして実行（stdio通信を使用）するため、
クライアントにはMCPサーバーを実行するコマンドを提供する必要があります。
（あるいは、MCPサーバーをSSEモードで実行し、クライアントに
接続方法を伝えることもできます。）

MCPサーバーをどのように実行するかにかかわらず、Serenaはデフォルトで、ログを表示し、MCPサーバーをシャットダウンできる小規模なWebベースのダッシュボードをlocalhostで起動します
（多くのクライアントがプロセスを正しくクリーンアップできないため）。
これやその他の設定は、[設定](#設定)および/または[コマンドライン引数](#コマンドライン引数)を提供することで調整できます。

##### uvxの使用

`uvx`を使用すると、明示的なローカルインストールなしで、リポジトリから直接最新バージョンのSerenaを実行できます。

```shell
uvx --from git+https://github.com/oraios/serena serena start-mcp-server
```

Serenaが提供するカスタマイズオプションの一部を確認するには、CLIを調べてください（詳細は以下を参照）。

###### ローカルインストール

1. リポジトリをクローンし、そのディレクトリに移動します。

   ```shell
   git clone https://github.com/oraios/serena
   cd serena
   ```

2. オプションで、ホームディレクトリの設定ファイルを編集します。

   ```shell
   uv run serena config edit
   ```

   デフォルト設定でよければ、この部分はスキップでき、Serenaを初めて実行する際に設定ファイルが作成されます。
3. `uv`でサーバーを実行します：

   ```shell
   uv run serena start-mcp-server
   ```

   serenaのインストールディレクトリ外から実行する場合は、必ずパスを渡してください。つまり、次のように使用します。

   ```shell
    uv run --directory /abs/path/to/serena serena start-mcp-server
   ```

##### Dockerの使用（実験的）

⚠️ Dockerサポートは現在実験的であり、いくつかの制限があります。使用する前に、[Dockerドキュメント](DOCKER.md)で重要な注意点をお読みください。

作業したいプロジェクトがすべて`/path/to/your/projects`にあると仮定して、Docker経由でSerena MCPサーバーを直接実行できます：

```shell
docker run --rm -i --network host -v /path/to/your/projects:/workspaces/projects ghcr.io/oraios/serena:latest serena start-mcp-server --transport stdio
```

`/path/to/your/projects`をプロジェクトディレクトリへの絶対パスに置き換えてください。Dockerアプローチには以下の利点があります：

* シェルコマンド実行のためのより良いセキュリティ分離
* ローカルに言語サーバーや依存関係をインストールする必要がない
* 異なるシステム間での一貫した環境

あるいは、リポジトリで提供されている`compose.yml`ファイルを使用してdocker composeを使用します。

詳細なセットアップ手順、設定オプション、既知の制限については、[Dockerドキュメント](DOCKER.md)を参照してください。

##### Nixの使用

Nixを使用していて、[`nix-command`と`flakes`機能を有効にしている](https://nixos.wiki/wiki/flakes)場合は、次のコマンドを使用してSerenaを実行できます：

```bash
nix run github:oraios/serena -- start-mcp-server --transport stdio
```

このリポジトリ（`github:oraios/serena`）を参照し、Nix flakeで使用することでSerenaをインストールすることもできます。パッケージは`serena`としてエクスポートされます。

#### SSEモード

ℹ️ stdioをプロトコルとして使用するMCPサーバーは、クライアント/サーバーアーキテクチャとしてはやや珍しいことに注意してください。サーバーの標準入出力ストリームを介して通信が行われるためには、サーバーがクライアントによって起動される必要があります。
言い換えれば、自分でサーバーを起動する必要はありません。クライアントアプリケーション（例：Claude Desktop）がこれを処理するため、起動コマンドで設定する必要があります。

代わりにHTTPベースの通信を使用するSSEモードを使用する場合、サーバーのライフサイクルは自分で管理します。
つまり、サーバーを起動し、クライアントに接続するためのURLを提供します。

`start-mcp-server`に`--transport sse`オプションを指定し、オプションでポートを指定するだけです。
例えば、ローカルインストールを使用してSerena MCPサーバーをSSEモードでポート9121で実行するには、
Serenaディレクトリからこのコマンドを実行します。

```shell
uv run serena start-mcp-server --transport sse --port 9121
```

そして、クライアントを`http://localhost:9121/sse`に接続するように設定します。

#### コマンドライン引数

Serena MCPサーバーは、SSEモードで実行するオプションや、
Serenaをさまざまな[コンテキストと操作モード](#モードとコンテキスト)に適応させるオプションを含む、幅広い追加のコマンドラインオプションをサポートしています。

利用可能なオプションのリストを取得するには、`--help`パラメータを付けて実行してください。

### 設定

Serenaは設定に関して非常に柔軟です。ほとんどのユーザーにとってはデフォルト設定で十分ですが、
いくつかのyamlファイルを編集することで、ニーズに合わせて完全に調整できます。ツールを無効にしたり、Serenaの指示
（`system_prompt`と呼ぶもの）を変更したり、プロンプトのみを提供するツールの出力を調整したり、ツール記述を調整したりすることもできます。

Serenaは4つの場所で設定されます：

1. すべてのクライアントとプロジェクトに適用される一般設定のための`serena_config.yml`。
   これはユーザーディレクトリの`.serena/serena_config.yml`にあります。
   明示的にファイルを作成しない場合、Serenaを初めて実行する際に自動生成されます。
   直接編集するか、以下を使用できます。

   ```shell
   uvx --from git+https://github.com/oraios/serena serena config edit
   ```

   （または`--directory`コマンドバージョンを使用）。
2. クライアントの設定で`start-mcp-server`に渡される引数（下記参照）。
   これは、それぞれのクライアントによって開始されるすべてのセッションに適用されます。特に、[context](#コンテキスト)パラメータは、
   Serenaが既存のツールやクライアントの能力に最適に調整されるように適切に設定する必要があります。
   詳細な説明を参照してください。`serena_config.yml`のすべてのエントリは、コマンドライン引数で上書きできます。
3. プロジェクト内の`.serena/project.yml`ファイル。これは、
   そのプロジェクトがアクティブ化されるたびに使用されるプロジェクトレベルの設定を保持します。このファイルは、そのプロジェクトでSerenaを初めて使用する際に自動生成されますが、
   以下で明示的に生成することもできます。

   ```shell
   uvx --from git+https://github.com/oraios/serena serena project generate-yml
   ```

   （または`--directory`コマンドバージョンを使用）。
4. コンテキストとモードを通じて。[モードとコンテキスト](#モードとコンテキスト)セクションで詳細を調べてください。

初期設定後、Serenaをどのように使用したいかに応じて、以下のセクションのいずれかに進んでください。

### プロジェクトのアクティベーションとインデックス作成

主に同じプロジェクトで作業している場合は、クライアントのMCP設定で`start-mcp-server`コマンドに`--project <path_or_name>`を渡すことで、起動時に常にそれをアクティブにするように設定できます。
これは、Claude CodeのようにMCPサーバーをプロジェクトごとに設定するクライアントに特に便利です。

それ以外の場合、推奨される方法は、LLMにプロジェクトをアクティブにするように依頼することです。絶対パスを提供するか、
過去にプロジェクトがアクティブ化された場合はその名前で依頼します。デフォルトのプロジェクト名はディレクトリ名です。

* 「プロジェクト/path/to/my_projectをアクティブにしてください」
* 「プロジェクトmy_projectをアクティブにしてください」

アクティブ化されたすべてのプロジェクトは自動的に`serena_config.yml`に追加され、各
プロジェクトに対して`.serena/project.yml`ファイルが生成されます。後者を調整して、
（アクティベーション中に参照する）名前やその他のオプションを変更することができます。同じ名前の
異なるプロジェクトがないことを確認してください。

ℹ️ 大規模なプロジェクトでは、Serenaのツールを高速化するためにプロジェクトをインデックス化することをお勧めします。そうしないと、最初の
ツール適用が非常に遅くなる可能性があります。
そのためには、プロジェクトディレクトリからこれを実行します（またはプロジェクトへのパスを引数として渡します）：

```shell
uvx --from git+https://github.com/oraios/serena serena project index
```

（または`--directory`コマンドバージョンを使用）。

### Claude Code

Serenaは、Claude Codeをより安価で強力にするための素晴らしい方法です！

プロジェクトディレクトリから、次のようなコマンドでserenaを追加します。

```shell
claude mcp add serena -- <serena-mcp-server> --context ide-assistant --project $(pwd)
```

ここで`<serena-mcp-server>`は[Serena MCPサーバーを実行する方法](#serena-mcpサーバーの実行)です。
例えば、`uvx`を使用する場合、次のように実行します。

```shell
claude mcp add serena -- uvx --from git+https://github.com/oraios/serena serena start-mcp-server --context ide-assistant --project $(pwd)
```

ℹ️ Serenaには指示テキストが付属しており、ClaudeがSerenaのツールを適切に使用するにはそれを読む必要があります。
  バージョン`v1.0.52`以降、claude codeはMCPサーバーの指示を読むため、これは**自動的に処理されます**。
  古いバージョンを使用している場合、またはClaudeが指示を読み込めない場合は、明示的に
  「Serenaの初期指示を読んでください」と依頼するか、`/mcp__serena__initial_instructions`を実行して指示テキストをロードできます。
  これを利用したい場合は、設定で`included_optional_tools`に`initial_instructions`を追加して、対応するツールを明示的に有効にする必要があります。
  新しい会話を開始するときや、圧縮操作の後にClaudeに指示を読ませる必要がある場合があることに注意してください。これにより、ClaudeがSerenaのツールを使用するように適切に設定された状態を維持できます。

### Codex

SerenaはOpenAIのCodex CLIでそのまま動作しますが、正しく動作させるためには`codex`コンテキストを使用する必要があります。（技術的な理由は、CodexがMCP仕様を完全にサポートしていないため、いくつかのツールの調整が必要だからです。）

Claude Codeとは異なり、CodexではMCPサーバーをプロジェクトごとではなくグローバルに追加します。
`~/.codex/config.toml`に以下を追加します（ファイルが存在しない場合は作成します）：

```toml
[mcp_servers.serena]
command = "uvx"
args = ["--from", "git+https://github.com/oraios/serena", "serena", "start-mcp-server", "--context", "codex"]
```

codexが起動したら、プロジェクトをアクティブにする必要があります。これは次のように言うことで行えます：

「serenaを使用して現在のディレクトリをプロジェクトとしてアクティブにしてください」

> プロジェクトをアクティブにしないと、Serenaのツールは使用できません！

以上です！`~/.codex/log/codex-tui.log`を見て、エラーが発生していないか確認してください。

設定で無効にしていない限り、Serenaダッシュボードは実行されますが、Codexのサンドボックス化のため、Webブラウザが
自動的に開かない場合があります。`http://localhost:24282/dashboard/index.html`（またはそのポートが
すでに使用されている場合はより高いポート）に手動でアクセスして開くことができます。

> Codexはツールが正常に実行されても`failed`と表示することがよくあります。これは問題ではなく、Codexのバグのようです。エラーメッセージにもかかわらず、すべてが期待どおりに動作します。

### その他のターミナルベースのクライアント

[Codex](https://github.com/openai/codex?tab=readme-ov-file#model-context-protocol-mcp)、
[Gemini-CLI](https://github.com/google-gemini/gemini-cli)、[Qwen3-Coder](https://github.com/QwenLM/Qwen3-Coder)、
[rovodev](https://community.atlassian.com/forums/Rovo-for-Software-Teams-Beta/Introducing-Rovo-Dev-CLI-AI-Powered-Development-in-your-terminal/ba-p/3043623)、
[OpenHands CLI](https://docs.all-hands.dev/usage/how-to/cli-mode)、[opencode](https://github.com/sst/opencode)など、MCPサーバーをサポートする多くのターミナルベースのコーディングアシスタントがあります。

これらは一般的にSerenaが提供するシンボリックツールの恩恵を受けます。ワークフロー、使用している他のMCPサーバー、
クライアントの内部能力に合わせて、独自のコンテキスト、モード、プロンプトを書いてSerenaのいくつかの側面をカスタマイズしたいかもしれません。

### Claude Desktop

[Claude Desktop](https://claude.ai/download)（WindowsおよびmacOSで利用可能）の場合、File / Settings / Developer / MCP Servers / Edit Configに移動し、
JSONファイル`claude_desktop_config.json`を開きます。
セットアップに応じて[実行コマンド](#running-the-serena-mcp-server)を使用して、`serena` MCPサーバー設定を追加します。

* ローカルインストール：

   ```json
   {
       "mcpServers": {
           "serena": {
               "command": "/abs/path/to/uv",
               "args": ["run", "--directory", "/abs/path/to/serena", "serena", "start-mcp-server"]
           }
       }
   }
   ```

* uvx：

   ```json
   {
       "mcpServers": {
           "serena": {
               "command": "/abs/path/to/uvx",
               "args": ["--from", "git+https://github.com/oraios/serena", "serena", "start-mcp-server"]
           }
       }
  }
  ```

* docker：

  ```json
   {
       "mcpServers": {
           "serena": {
               "command": "docker",
               "args": ["run", "--rm", "-i", "--network", "host", "-v", "/path/to/your/projects:/workspaces/projects", "ghcr.io/oraios/serena:latest", "serena", "start-mcp-server", "--transport", "stdio"]
           }
       }
   }
   ```

Windowsでパスにバックスラッシュを含むパスを使用する場合
（フォワードスラッシュも使用できることに注意）、正しくエスケープ（`\\`）してください。

以上です！設定を保存し、Claude Desktopを再起動してください。最初のプロジェクトをアクティブにする準備ができました。

ℹ️ 追加の引数を使用して実行コマンドをさらにカスタマイズできます（[上記](#コマンドライン引数)参照）。

注意：WindowsとmacOSにはAnthropicによる公式のClaude Desktopアプリケーションがありますが、Linuxには[オープンソースの
コミュニティ版](https://github.com/aaddrick/claude-desktop-debian)があります。

⚠️ Claudeを閉じるとシステムトレイに最小化されるだけなので、Claude Desktopアプリケーションを完全に終了するようにしてください – 少なくともWindowsでは。

⚠️ 一部のクライアントはゾンビプロセスを残す可能性があります。その場合は手動で見つけて終了させる必要があります。
    Serenaでは、[ダッシュボード](#serenaのログダッシュボードとguiツール)を有効にして、気づかれないプロセスを防ぎ、ダッシュボードを
    Serenaのシャットダウンに使用することもできます。

再起動後、チャットインターフェースにSerenaのツールが表示されるはずです（小さなハンマーアイコンに注目）。

Claude DesktopでのMCPサーバーに関する詳細については、[公式クイックスタートガイド](https://modelcontextprotocol.io/quickstart/user)を参照してください。

### MCPコーディングクライアント（Cline, Roo-Code, Cursor, Windsurfなど）

MCPサーバーであるSerenaは、どのMCPクライアントにも含めることができます。上記と同じ設定で、
おそらくクライアント固有の小さな変更を加えるだけで、動作するはずです。人気の
既存のコーディングアシスタント（IDE拡張機能またはVSCodeのようなIDE）のほとんどは、
MCPサーバーへの接続をサポートしています。これらの統合には、MCPクライアントの設定で`args`に`"--context", "ide-assistant"`を追加して、**`ide-assistant`コンテキストを使用することを推奨**します。Serenaを含めると、シンボリック操作のためのツールを提供することで、一般的にパフォーマンスが向上します。

この場合、使用料金の請求は選択したクライアントによって引き続き管理されます
（Claude Desktopクライアントとは異なります）。しかし、次のような理由で、このようなアプローチでSerenaを使用したい場合があるかもしれません：

1. すでにコーディングアシスタント（ClineやCursorなど）を使用していて、それをより強力にしたいだけ。
2. Linuxを使用していて、[コミュニティ作成のClaude Desktop](https://github.com/aaddrick/claude-desktop-debian)を使用したくない。
3. SerenaをIDEに緊密に統合し、そのための支払いを厭わない。

### ローカルGUIとフレームワーク

ここ数ヶ月で、強力なローカルGUIを実行し、
それをMCPサーバーに接続できるいくつかの技術が登場しました。これらはSerenaとすぐに連携できます。
これを提供する主要なオープンソースGUI技術には、
[Jan](https://jan.ai/docs/mcp)、[OpenHands](https://github.com/All-Hands-AI/OpenHands/)、
[OpenWebUI](https://docs.openwebui.com/openapi-servers/mcp)、[Agno](https://docs.agno.com/introduction/playground)があります。
これらにより、SerenaをほぼすべてのLLM（ローカルで実行されているものを含む）と組み合わせることができ、さまざまな他の統合が提供されます。

## 詳細な使用方法と推奨事項

### ツール実行

Serenaは、セマンティックなコード検索ツールと編集機能、シェル実行を組み合わせたものです。
Serenaの動作は、[モードとコンテキスト](#モードとコンテキスト)を通じてさらにカスタマイズできます。
ツールの完全なリストは[以下](#ツール一覧)にあります。

すべてのツールの使用が一般的に推奨されます。これにより、Serenaは最大の価値を提供できます。
シェルコマンド（特にテスト）を実行することによってのみ、Serenaは自律的に間違いを特定し修正できます。

#### シェル実行と編集ツール

ただし、`execute_shell_command`ツールは任意のコード実行を許可することに注意してください。
SerenaをMCPサーバーとして使用する場合、クライアントは通常、
ツールを実行する前にユーザーに許可を求めますので、ユーザーが実行パラメータを事前に検査する限り、
これは問題にはならないはずです。
しかし、懸念がある場合は、プロジェクトの
.yml設定ファイルで特定のコマンドを無効にすることを選択できます。
コードベースを変更せずに、純粋にコードを分析し実装を提案するためにSerenaを使用したい場合は、プロジェクト設定ファイルで`read_only: true`を設定することで読み取り専用モードを有効にできます。
これにより、すべての編集ツールが自動的に無効になり、コードベースへの変更を防ぎながら、
すべての分析および探索機能は引き続き使用できます。

一般的に、作業をバックアップし、バージョン管理システムを使用して、
作業内容を失わないようにしてください。

### モードとコンテキスト

Serenaの動作とツールセットは、コンテキストとモードを使用して調整できます。
これらにより、ワークフローとSerenaが動作する環境に最適に適合するように高度なカスタマイズが可能です。

#### コンテキスト

コンテキストは、Serenaが動作する一般的な環境を定義します。
これは、初期のシステムプロンプトと利用可能なツールのセットに影響を与えます。
コンテキストは、Serenaの起動時（例：MCPサーバーのCLIオプションまたはエージェントスクリプト内）に設定され、アクティブなセッション中には変更できません。

Serenaには事前定義されたコンテキストが付属しています：

* `desktop-app`：Claude Desktopなどのデスクトップアプリケーションでの使用に合わせて調整されています。これがデフォルトです。
* `agent`：Serenaがより自律的なエージェントとして機能するシナリオ向けに設計されています。例えば、Agnoと使用する場合などです。
* `ide-assistant`：VSCode、Cursor、ClineなどのIDEへの統合に最適化されており、エディタ内でのコーディング支援に焦点を当てています。
使用している統合の種類に最も一致するコンテキストを選択してください。

Serenaを起動する際に、`--context <context-name>`を使用してコンテキストを指定します。
パラメータリストが指定されている場合（例：Claude Desktop）、リストに2つのパラメータを追加する必要があることに注意してください。

OpenAI互換のツール記述を使用する必要があるローカルサーバー（Llama.cppなど）を使用している場合は、`agent`の代わりに`oaicompat-agent`コンテキストを使用してください。

#### モード

モードは、特定の種類のタスクや対話スタイルに合わせてSerenaの動作をさらに調整します。複数のモードを同時にアクティブにすることができ、それらの効果を組み合わせることができます。モードはシステムプロンプトに影響を与え、特定のツールを除外することで利用可能なツールのセットを変更することもできます。

組み込みモードの例：

* `planning`：Serenaを計画および分析タスクに集中させます。
* `editing`：Serenaを直接的なコード変更タスクに最適化します。
* `interactive`：会話形式の、やり取りのある対話スタイルに適しています。
* `one-shot`：レポートや初期計画の生成によく使用される、単一の応答で完了すべきタスク用にSerenaを設定します。
* `no-onboarding`：特定のセッションで不要な場合、初期のオンボーディングプロセスをスキップします。
* `onboarding`：（通常は自動的にトリガーされる）プロジェクトのオンボーディングプロセスに焦点を当てます。

モードは起動時に設定できますが（コンテキストと同様）、セッション中に_動的に切り替える_こともできます。LLMに`switch_modes`ツールを使用して異なるモードのセットをアクティブにするように指示できます（例：「planningモードとone-shotモードに切り替えてください」）。

Serenaを起動する際に、`--mode <mode-name>`を使用してモードを指定します。複数のモードを指定できます。例：`--mode planning --mode no-onboarding`。

:warning: **モードの互換性**：モードを組み合わせることはできますが、一部は意味的に互換性がない場合があります（例：`interactive`と`one-shot`）。Serenaは現在、互換性のない組み合わせを防ぎません。賢明なモード設定を選択するのはユーザー次第です。

#### カスタマイズ

独自のコンテキストやモードを作成して、Serenaをニーズに正確に合わせることができます。これには2つの方法があります：

* SerenaのCLIを使用してモードとコンテキストを管理できます。以下を確認してください。

    ```shell
    uvx --from git+https://github.com/oraios/serena serena mode --help
    ```

    および

    ```shell
    uvx --from git+https://github.com/oraios/serena serena context --help
    ```

    _注意_：カスタムコンテキスト/モードは、`<home>/.serena`内の単なるYAMLファイルであり、その名前（`.yml`拡張子なしのファイル名）で自動的に登録され、使用可能になります。SerenaのCLIを使用したくない場合は、任意の方法で作成および管理できます。
* **外部YAMLファイルの使用**：Serenaを起動する際に、コンテキストまたはモードのカスタム`.yml`ファイルへの絶対パスを提供することもできます。

このカスタマイズにより、Serenaを特定のプロジェクト要件や個人の好みに深く統合し、適応させることができます。

### オンボーディングとメモリ

デフォルトでは、Serenaはプロジェクトで初めて起動されたときに**オンボーディングプロセス**を実行します。
オンボーディングの目的は、Serenaがプロジェクトに慣れ、
将来の対話で利用できるメモリを保存することです。
LLMがオンボーディングを完了できず、実際に
それぞれのメモリをディスクに書き込まない場合、明示的にそうするように依頼する必要があるかもしれません。

オンボーディングでは通常、プロジェクトから多くのコンテンツを読み込むため、
コンテキストが埋まります。そのため、オンボーディングが完了したら、
別の会話に切り替えることをお勧めします。
オンボーディング後、メモリをざっと見て、
必要に応じて編集または追加することをお勧めします。

**メモリ**は、プロジェクトディレクトリの`.serena/memories/`に保存されるファイルで、
エージェントは後の対話で読み込むことを選択できます。
必要に応じて自由に読み取り、調整してください。手動で新しいものを追加することもできます。
`.serena/memories/`ディレクトリ内のすべてのファイルがメモリファイルです。
Serenaがプロジェクトで作業を開始するたびに、メモリのリストが
提供され、エージェントはそれらを読み取ることを決定できます。
メモリはSerenaでのユーザーエクスペリエンスを大幅に向上させることがわかりました。

### プロジェクトの準備

#### コードベースの構造化

Serenaはコード構造を使用してコードの検索、読み取り、編集を行います。これは、
構造化されたコードではうまく機能しますが、完全に非構造化されたコード（巨大で非モジュールな関数を持つ「神クラス」など）ではパフォーマンスが低下する可能性があることを意味します。
さらに、静的に型付けされていない言語では、型アノテーションが非常に有益です。

#### クリーンな状態から始める

コード生成タスクは、クリーンなgit状態から始めるのが最善です。これにより、
変更を検査しやすくなるだけでなく、モデル自体も
`git diff`を呼び出すことで何を変更したかを確認し、
それによって自身を修正したり、必要に応じてフォローアップの会話で作業を続けたりする機会が得られます。

:warning: **重要**：Serenaはシステムネイティブの行末を使用してファイルに書き込み、
git diffを見たい場合があるため、Windowsでは
`git config core.autocrlf`を`true`に設定することが重要です。
Windowsで`git config core.autocrlf`が`false`に設定されていると、行末だけが原因で
巨大なdiffが発生する可能性があります。Windowsではこのgit設定をグローバルに有効にすることをお勧めします：

```shell
git config --global core.autocrlf true
```

#### ロギング、リンティング、自動テスト

Serenaは、情報を収集し、アクションを実行し、結果を振り返るという_エージェントループ_で
タスクを正常に完了できます。
ただし、Serenaはデバッガを使用できません。プログラム実行の結果、
リンティング結果、テスト結果に依存して、アクションの正しさを評価する必要があります。
したがって、意味のある解釈可能な出力（ログメッセージなど）を生成するように設計され、
テストカバレッジが良好なソフトウェアは、Serenaにとって作業がはるかに簡単になります。

一般的に、すべてのリンティングチェックとテストがパスする状態から編集タスクを開始することをお勧めします。

### プロンプト戦略

特に自明でないタスクについては、実際に実装する前にタスクを概念化し計画するのに時間を費やすことが、
より良い結果を達成し、管理感を高め、ループにとどまるのに役立つことが多いことがわかりました。
Serenaがコンテキストを構築するために多くのコードを読むかもしれない1つのセッションで詳細な計画を立て、
その後、別のセッションで（おそらく適切なメモリを作成した後に）実装を続けることができます。

### コード編集における潜在的な問題

私たちの経験では、LLMは数えるのが苦手です。つまり、
コードブロックを正しい場所に挿入するのに問題があります。ほとんどの編集操作は
シンボリックレベルで実行できるため、この問題は克服できます。しかし、時には
行レベルの挿入が役立つこともあります。

Serenaは、編集する行番号とコードブロックを再確認するように指示されていますが、
問題が発生した場合は、コードの編集方法を明示的に指示すると役立つ場合があります。
Serenaの編集能力をより堅牢にするために取り組んでいます。

### コンテキスト不足

長く複雑なタスクや、Serenaが多くのコンテンツを読み込んだタスクでは、
コンテキストトークンの制限に近づくことがあります。その場合、
新しい会話で続けるのが良い考えです。Serenaには、現在の進行状況と
続行に必要なすべての関連情報の要約を作成するための専用ツールがあります。この要約を作成して
メモリに書き込むように要求できます。その後、新しい会話で、Serenaにメモリを読んで
タスクを続けるように依頼するだけです。私たちの経験では、これは非常にうまく機能しました。良い面として、
単一のセッションでは要約が関与しないため、Serenaは通常道に迷うことはありません（内部で要約する
他のエージェントとは異なります）。また、時々
正しい軌道に乗っているかどうかを確認するように指示されています。

さらに、Serenaはコンテキストを節約するように指示されています
（例えば、コードシンボルの本体を不必要に読まないように）。
しかし、Claudeは節約があまり得意ではないことがわかりました（Geminiの方が優れているようです）。
不要であることがわかっている場合は、本体を読まないように明示的に指示できます。

### 他のMCPサーバーとの組み合わせ

MCPクライアントを介してSerenaを使用する場合、他のMCPサーバーと一緒に使用できます。
ただし、ツール名の衝突に注意してください！上記でそれに関する情報を参照してください。

現在、人気のFilesystem MCPサーバーとの衝突があります。Serenaも
ファイルシステム操作を提供するため、これらを同時に有効にする必要はほとんどないでしょう。

### Serenaのログ：ダッシュボードとGUIツール

Serenaは、現在のセッションのログにアクセスするための2つの便利な方法を提供します：

* **Webベースのダッシュボード**経由（デフォルトで有効）

    これはすべてのプラットフォームでサポートされています。
    デフォルトでは、`http://localhost:24282/dashboard/index.html`でアクセスできますが、
    デフォルトポートが利用できない場合や複数のインスタンスが実行されている場合は、より高いポートが使用されることがあります。

* **GUIツール**経由（デフォルトで無効）

    これは主にWindowsでサポートされていますが、Linuxでも動作する可能性があります。macOSはサポートされていません。

どちらもSerenaの設定ファイル（`serena_config.yml`、上記参照）で有効化、設定、無効化できます。
有効にすると、Serenaエージェント/MCPサーバーが起動するとすぐに自動的に開きます。
設定で`record_tool_usage_stats: True`を設定すると、WebダッシュボードにSerenaのツールの使用統計が表示されます。

ログの表示に加えて、両方のツールでSerenaエージェントをシャットダウンできます。
この機能は、Claude Desktopのようなクライアントが自身を閉じたときにMCPサーバーのサブプロセスを終了できない場合があるために提供されています。

### トラブルシューティング

Claude DesktopでのMCPサーバーのサポートおよびさまざまなMCPサーバーSDKは比較的新しい開発であり、不安定性を示す可能性があります。

MCPサーバーの動作構成は、プラットフォームごと、
クライアントごとに異なる場合があります。相対パスは
エラーの原因となる可能性があるため、常に絶対パスを使用することをお勧めします。言語サーバーは別のサブプロセスで実行されており、asyncioで呼び出されます – 時々
クライアントがクラッシュさせることがあります。Serenaのログウィンドウを有効にしていて、それが消えた場合は、何が起こったかがわかります。

一部のクライアントはMCPサーバーを適切に終了しない場合があります。ハングしているpythonプロセスに注意し、必要に応じて手動で終了してください。

## 他のコーディングエージェントとの比較

私たちの知る限り、Serenaは、
APIキーや
サブスクリプションを必要とせずに、すべての機能が
MCPサーバーを介して利用できる最初のフル機能のコーディングエージェントです。

### サブスクリプションベースのコーディングエージェント

多くの著名なサブスクリプションベースのコーディングエージェントは、
Windsurf、Cursor、VSCodeなどのIDEの一部です。
Serenaの機能は、Cursorのエージェント、WindsurfのCascade、または
VSCodeのエージェントモードに似ています。

Serenaには、サブスクリプションが不要であるという利点があります。
潜在的な欠点は、
IDEに直接統合されていないため、新しく書かれたコードの検査が
シームレスではないことです。

より技術的な違いは次のとおりです：

* Serenaは特定のIDEやCLIに縛られていません。
  SerenaのMCPサーバーはどのMCPクライアント（一部のIDEを含む）でも使用でき、
  Agnoベースのエージェントはその機能を適用する追加の方法を提供します。
* Serenaは特定のLLMやAPIに縛られていません。
* Serenaは言語サーバーを使用してコードをナビゲートおよび編集するため、コードのシンボリックな
  理解を持っています。
  IDEベースのツールは、多くの場合、RAGベースまたは純粋にテキストベースのアプローチを使用しており、これは
  特に大規模なコードベースではあまり強力ではありません。
* Serenaはオープンソースでコードベースが小さいため、簡単に拡張および
  変更できます。

### APIベースのコーディングエージェント

サブスクリプションベースのエージェントの代替案は、Claude
Code、Cline、Aider、Roo CodeなどのAPIベースのエージェントであり、使用コストは基盤となるLLMのAPIコストに直接対応します。
それらのいくつか（Clineなど）は、拡張機能としてIDEに含めることさえできます。
それらはしばしば非常に強力であり、主な欠点は（潜在的に非常に高い）APIコストです。

Serena自体はAPIベースのエージェントとして使用できます（上記のAgnoに関するセクションを参照）。
私たちはまだSerena用のCLIツールや
専用のIDE拡張機能を書いていません（後者については、
SerenaはすでにMCPサーバーをサポートするどのIDEでも使用できるため、おそらく必要ないでしょう）。
Claude CodeのようなCLIツールとしてのSerenaの需要があれば、
書くことを検討します。

Serenaと他のAPIベースのエージェントの主な違いは、Serenaは
MCPサーバーとしても使用できるため、
APIキーを必要とせず、APIコストを回避できることです。これはSerenaのユニークな機能です。

### その他のMCPベースのコーディングエージェント

[DesktopCommander](https://github.com/wonderwhy-er/DesktopCommanderMCP)や
[codemcp](https://github.com/ezyang/codemcp)など、コーディング用に設計された他のMCPサーバーがあります。
しかし、私たちの知る限り、それらのいずれもセマンティックなコード
検索および編集ツールを提供していません。それらは純粋にテキストベースの分析に依存しています。
言語サーバーとMCPの統合こそが、Serenaをユニークにし、
特に大規模なコードベースの文脈で、困難なコーディングタスクに対して非常に強力にするものです。

## 謝辞

Serenaは、いくつかの既存のオープンソース技術の上に構築しました。最も重要なものは次のとおりです：

1. [multilspy](https://github.com/microsoft/multilspy)。
   言語サーバー実装をラップし、Pythonを介した対話用に適応させるライブラリで、
   私たちのライブラリSolid-LSP（src/solidlsp）の基礎を提供しました。
   Solid-LSPは純粋な同期LSP呼び出しを提供し、Serenaが必要とするシンボリックロジックで
   元のライブラリを拡張します。
2. [Python MCP SDK](https://github.com/modelcontextprotocol/python-sdk)
3. [Agno](https://github.com/agno-agi/agno)および
   関連する[agent-ui](https://github.com/agno-agi/agent-ui)。
   これらを使用して、SerenaがMCPをサポートするモデルを超えて、
   どのモデルでも動作できるようにします。
4. Solid-LSPを通じて使用するすべての言語サーバー。

これらのプロジェクトがなければ、Serenaは不可能だったでしょう（または、構築が大幅に困難だったでしょう）。

## Serenaのカスタマイズと拡張

SerenaのAI機能を独自のアイデアで拡張するのは簡単です。
`serena.agent.Tool`をサブクラス化して新しいツールを実装し、
ツールの要件に一致するシグネチャで`apply`メソッドを実装するだけです。
実装されると、`SerenaAgent`は自動的に新しいツールにアクセスできるようになります。

[新しいプログラミング言語のサポートを追加する](/.serena/memories/adding_new_language_support_guide.md)のも比較的簡単です。

コミュニティが何を思いつくか楽しみにしています！
貢献の詳細については、[貢献ガイドライン](/CONTRIBUTING.md)を参照してください。

## ツール一覧

以下は、Serenaのデフォルトツールのリストと簡単な説明です（`uv run serena tools list`の出力）：

* `activate_project`: 名前でプロジェクトをアクティブにします。
* `check_onboarding_performed`: プロジェクトのオンボーディングが既に実行されたかどうかを確認します。
* `create_text_file`: プロジェクトディレクトリにファイルを作成/上書きします。
* `delete_memory`: Serenaのプロジェクト固有のメモリストアからメモリを削除します。
* `execute_shell_command`: シェルコマンドを実行します。
* `find_file`: 指定された相対パスでファイルを検索します。
* `find_referencing_symbols`: 指定された場所のシンボルを参照しているシンボルを検索します（オプションで型でフィルタリング）。
* `find_symbol`: 指定された名前/部分文字列を持つシンボルをグローバル（またはローカル）に検索します（オプションで型でフィルタリング）。
* `get_symbols_overview`: 指定されたファイルで定義されているトップレベルシンボルの概要を取得します。
* `insert_after_symbol`: 指定されたシンボルの定義の末尾にコンテンツを挿入します。
* `insert_before_symbol`: 指定されたシンボルの定義の先頭にコンテンツを挿入します。
* `list_dir`: 指定されたディレクトリのファイルとディレクトリを一覧表示します（オプションで再帰的に）。
* `list_memories`: Serenaのプロジェクト固有のメモリストアにあるメモリを一覧表示します。
* `onboarding`: オンボーディングを実行します（プロジェクト構造と、テストやビルドなどの本質的なタスクを特定します）。
* `prepare_for_new_conversation`: 新しい会話の準備のための指示を提供します（必要なコンテキストで続行するため）。
* `read_file`: プロジェクトディレクトリ内のファイルを読み取ります。
* `read_memory`: Serenaのプロジェクト固有のメモリストアから指定された名前のメモリを読み取ります。
* `replace_regex`: 正規表現を使用してファイル内のコンテンツを置換します。
* `replace_symbol_body`: シンボルの完全な定義を置換します。
* `search_for_pattern`: プロジェクト内でパターンを検索します。
* `think_about_collected_information`: 収集された情報の完全性について考えるための思考ツール。
* `think_about_task_adherence`: エージェントが現在のタスクにまだ沿っているかどうかを判断するための思考ツール。
* `think_about_whether_you_are_done`: タスクが本当に完了したかどうかを判断するための思考ツール。
* `write_memory`: 名前付きメモリ（将来の参照用）をSerenaのプロジェクト固有のメモリストアに書き込みます。

デフォルトで無効になっており、コンテキストやモードなどを通じて明示的に有効にする必要があるツールがいくつかあります。
デフォルトのコンテキストのいくつかがこれらのツールの一部を有効にすることに注意してください。例えば、`desktop-app`コンテキストは`execute_shell_command`ツールを有効にします。

オプションツールの完全なリストは次のとおりです（`uv run serena tools list --only-optional`の出力）：

* `delete_lines`: ファイル内の行の範囲を削除します。
* `get_current_config`: アクティブおよび利用可能なプロジェクト、ツール、コンテキスト、モードなど、エージェントの現在の設定を出力します。
* `initial_instructions`: 現在のプロジェクトの初期指示を取得します。
    システムプロンプトを設定できない設定（例：Claude Desktopのように制御できないクライアント）でのみ使用する必要があります。
* `insert_at_line`: ファイルの指定された行にコンテンツを挿入します。
* `jet_brains_find_referencing_symbols`: 指定されたシンボルを参照しているシンボルを検索します。
* `jet_brains_find_symbol`: 指定された名前/部分文字列を持つシンボルをグローバル（またはローカル）に検索します（オプションで型でフィルタリング）。
* `jet_brains_get_symbols_overview`: 指定されたファイル内のトップレベルシンボルの概要を取得します。
* `remove_project`: Serena設定からプロジェクトを削除します。
* `replace_lines`: ファイル内の行の範囲を新しいコンテンツで置換します。
* `restart_language_server`: 言語サーバーを再起動します。Serenaを介さない編集が行われた場合に必要になることがあります。
* `summarize_changes`: コードベースに加えられた変更を要約するための指示を提供します。
* `switch_modes`: 名前のリストを提供してモードをアクティブにします。
