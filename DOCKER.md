# SerenaのDockerセットアップ（実験的）

⚠️ **実験的機能**: SerenaのDockerセットアップは現在実験的であり、いくつかの制限があります。SerenaでDockerを使用する前に、このドキュメント全体をお読みください。

## 概要

Dockerサポートにより、Serenaを隔離されたコンテナ環境で実行できます。これにより、シェルツールのセキュリティ分離が向上し、異なるシステム間で一貫した依存関係が提供されます。

## 利点

- **より安全なシェルツールの実行**: コマンドは隔離されたコンテナ環境で実行されます
- **一貫した依存関係**: ホストシステムで言語サーバーと依存関係を管理する必要がありません
- **クロスプラットフォームサポート**: Windows、macOS、Linuxで一貫して動作します

## 重要な制限と注意点

### 1. 設定ファイルの競合

⚠️ **重要**: Dockerはパスの競合を避けるために、別の設定ファイル（`serena_config.docker.yml`）を使用します。Dockerで実行する場合：
- コンテナのパスが設定に保存されます（例：`/workspaces/serena/...`）
- これらのパスは非Dockerでの使用と互換性がありません
- Dockerを使用した後は、手動で設定を調整しないと、直接非Dockerでの使用に戻すことはできません

### 2. プロジェクトのアクティベーションの制限

- **マウントされたディレクトリのみ機能します**: プロジェクトにアクセスするには、ボリュームとしてマウントする必要があります
- マウントされたディレクトリ外のプロジェクトはアクティベートまたはアクセスできません
- デフォルトのセットアップでは、現在のディレクトリのみがマウントされます

### 3. GUIウィンドウの無効化

- GUIログウィンドウオプションは、Docker環境では自動的に無効になります
- 代わりにWebダッシュボードを使用してください（下記参照）

### 4. ダッシュボードのポート設定

Webダッシュボードは、デフォルトでポート24282（0x5EDA）で実行されます。これは環境変数を使用して設定できます：

```bash
# デフォルトポートを使用
docker-compose up serena

# カスタムポートを使用
SERENA_DASHBOARD_PORT=8080 docker-compose up serena
```

⚠️ **注意**: ローカルポートが使用中の場合は、環境変数を使用して別のポートを指定する必要があります。

### 5. Windowsでの改行コードの問題

⚠️ **Windowsユーザー**: 改行コードの不一致の可能性に注意してください：
- Dockerコンテナ内で編集されたファイルは、Unixの改行コード（LF）を使用する場合があります
- Windowsシステムは、Windowsの改行コード（CRLF）を期待する場合があります
- これは、バージョン管理やテキストエディタで問題を引き起こす可能性があります
- Gitの設定を適切に行ってください：`git config core.autocrlf true`

## クイックスタート

### Docker Composeの使用（推奨）

1. **本番モード**（SerenaをMCPサーバーとして使用する場合）：
   ```bash
   docker-compose up serena
   ```

2. **開発モード**（ソースコードをマウント）：
   ```bash
   docker-compose up serena-dev
   ```

注意：プロジェクトのボリュームマウントをカスタマイズするには、`compose.yaml`ファイルを編集してください。

### Dockerを直接使用する

```bash
# イメージをビルド
docker build -t serena .

# 現在のディレクトリをマウントして実行
docker run -it --rm \
  -v "$(pwd)":/workspace \
  -p 9121:9121 \
  -p 24282:24282 \
  -e SERENA_DOCKER=1 \
  serena
```

### マージComposeファイルでDocker Composeを使用する

マージファイルでDocker Composeを使用するには、`compose.override.yml`ファイルを作成して設定をカスタマイズできます：

```yaml
services:
  serena:
    # プロジェクトで作業するには、ボリュームとしてマウントする必要があります：
    volumes:
      - ./my-project:/workspace/my-project
      - /path/to/another/project:/workspace/another-project
    # IDEアシスタントオプションのコンテキストを追加します：
    command:
      - "uv run --directory . serena-mcp-server --transport sse --port 9121 --host 0.0.0.0 --context ide-assistant"
```

マージファイルの使用に関する詳細については、[DockerマージComposeファイルのドキュメント](https://docs.docker.com/compose/how-tos/multiple-compose-files/merge/)を参照してください。

## ダッシュボードへのアクセス

実行後、Webダッシュボードにアクセスします：
- デフォルト：http://localhost:24282/dashboard
- カスタムポート：http://localhost:${SERENA_DASHBOARD_PORT}/dashboard

## ボリュームマウント

プロジェクトで作業するには、ボリュームとしてマウントする必要があります：

```yaml
# compose.yaml内
volumes:
  - ./my-project:/workspace/my-project
  - /path/to/another/project:/workspace/another-project
```

## 環境変数

- `SERENA_DOCKER=1`: Docker環境を示すために自動的に設定されます
- `SERENA_PORT`: MCPサーバーポート（デフォルト：9121）
- `SERENA_DASHBOARD_PORT`: Webダッシュボードポート（デフォルト：24282）
- `INTELEPHENSE_LICENSE_KEY`: Intelephense PHP LSPプレミアム機能のライセンスキー（オプション）

## トラブルシューティング

### ポートが既に使用されている

「port already in use」エラーが表示された場合：
```bash
# ポートを使用しているものを確認
lsof -i :24282  # macOS/Linux
netstat -ano | findstr :24282  # Windows

# 別のポートを使用
SERENA_DASHBOARD_PORT=8080 docker-compose up serena
```

### 設定の問題

Dockerの設定をリセットする必要がある場合：
```bash
# Docker固有の設定を削除
rm serena_config.docker.yml

# Serenaは次回実行時に新しいものを自動生成します
```

### プロジェクトアクセスの問題

プロジェクトが正しくマウントされていることを確認してください：
- `docker-compose.yaml`のボリュームマウントを確認
- 外部プロジェクトには絶対パスを使用
- マウントされたディレクトリの権限を確認

## 移行パス

Dockerと非Dockerの使用を切り替えるには：

1. **Dockerから非Dockerへ**:
   - `serena_config.yml`のプロジェクトパスを手動で編集
   - コンテナパスをホストパスに変更
   - または、環境ごとに別の設定ファイルを使用

2. **非DockerからDockerへ**:
   - プロジェクトはコンテナパスで再登録されます
   - 元の設定は変更されません

## 今後の改善点

私たちは以下に取り組んでいます：
- 環境間の自動設定移行
- より良いプロジェクトパスの処理
- 動的なポート割り当て
- Windowsの改行コードの処理
