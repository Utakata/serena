# MCPOとCloudflare Tunnelを介してSerena MCPサーバーをChatGPTに接続する

このガイドでは、**ローカルで実行されているSerena MCPサーバー**（MCPOを利用）を**Cloudflare Tunnel**を使用してインターネットに公開し、それを**ツールアクセスを持つカスタムGPTとしてChatGPT**に接続する方法を説明します。

設定が完了すると、ChatGPTはあなたのコードベース、シェル、ファイルシステムに直接アクセスできる強力な**コーディングエージェント**になります — ですから**セキュリティに関する注意をよくお読みください**。

---
## 前提条件

[uv](https://docs.astral.sh/uv/getting-started/installation/)と
[cloudflared](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/)がインストールされていることを確認してください。

## 1. MCPO経由でSerena MCPサーバーを起動する

次のコマンドを実行して、Serenaをhttpサーバーとして起動します（ポート8000を想定）：

```bash
uvx mcpo --port 8000 --api-key <YOUR_SECRET_KEY> -- \
  uvx --from git+https://github.com/oraios/serena \
  serena start-mcp-server --context chatgpt --project $(pwd)
```

- `--api-key`はサーバーを保護するために必要です。
- `--project`はコードベースのルートを指す必要があります。

他のオプションも使用でき、複数のプロジェクトで作業したい場合や
後でアクティブにしたい場合は`--project`を渡す必要はありません。参照してください

```shell
uvx --from git+https://github.com/oraios/serena serena start-mcp-server --help
```

---

## 2. Cloudflare Tunnelを使用してサーバーを公開する

実行：

```bash
cloudflared tunnel --url http://localhost:8000
```

これにより、次のような**公開HTTPS URL**が得られます：

```
https://serena-agent-tunnel.trycloudflare.com
```

これで、サーバーは安全にインターネットに公開されました。

---

## 3. ChatGPT（カスタムGPT）に接続する

### 手順：

1. [ChatGPT → GPTを探す → 作成](https://chat.openai.com/gpts/editor)に移動します
2. セットアップ中に、**「APIを追加」**をクリックします
3. 認証タイプを**Bearer**として**APIキー認証**を設定し、MCPOサーバーを起動するために使用したAPIキーを入力します。
4. **スキーマ**セクションで、**URLからインポート**をクリックし、前のステップで取得したURLで`<cloudflared_url>/openapi.json`を貼り付けます。
5. インポートされたJSONスキーマの先頭に次の行を追加します：
    ```
     "servers": ["url": "<cloudflared_url>"],
    ```
   **重要**：URLの末尾にスラッシュを含めないでください！

ChatGPTはスキーマを読み取り、自動的に関数を作成します。

---

## セキュリティ警告 — よくお読みください

設定と有効になっているツールによっては、SerenaのMCPサーバーは次のことを行う可能性があります：
- **任意のシェルコマンド**を実行する
- **コードベース内のファイル**を読み取り、書き込み、変更する

これにより、ChatGPTはあなたのマシン上のリモート開発者と同じ権限を持ちます。

### ⚠️ 主要なルール：
- **APIキーを絶対に公開しないでください**
- **必要な場合にのみこのサーバーを公開し**、その使用を監視してください。

プロジェクトの`.serena/project.yml`またはグローバル設定で、次のようなツールを無効にできます：

```yaml
excluded_tools:
  - execute_shell_command
  - ...
read_only: true
```

読み取り専用またはより安全なエージェントが必要な場合は、これを強くお勧めします。


---

## 最後に

この設定により、ChatGPTは**ローカルコード上で実行される**コーディングアシスタントになり、設定に応じてインデックス作成、検索、編集、さらにはシェルコマンドの実行まで可能になります。

責任を持って使用し、セキュリティを念頭に置いてください。
