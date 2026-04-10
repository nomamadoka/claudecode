# Slack × Claude Code 連携セットアップガイド

## このドキュメントについて

このドキュメントは、**Slack管理者**向けに、Claude Code（AIコーディングツール）がSlack上のメッセージや画像を読み取れるようにするための設定手順をまとめたものです。

---

## 背景：なぜこの設定が必要なのか

### 現状の問題

Slackには「Claude」というAIアプリを追加できます。スレッドで `@Claude` とメンションすると、AIが応答してくれます。

しかし、`@Claude` への指示が**Claude Code（コード作業用の環境）**に転送された場合、Claude CodeからはSlack上の画像やファイルを見ることができません。これは、Claude CodeとSlackが直接つながっていないためです。

### この設定で解決できること

「Slack MCP サーバー」という仕組みを追加することで、Claude CodeがSlackのメッセージや画像を直接読み取れるようになります。

### MCP（エムシーピー）とは

MCPは「Model Context Protocol」の略で、AIツールに外部サービスを接続するための共通規格です。プラグインのようなものだと思ってください。Slack用のMCPプラグインを追加すると、AIがSlackの情報にアクセスできるようになります。

---

## 前提条件

| 項目 | 内容 |
|------|------|
| 費用 | **無料**（追加費用なし） |
| 必要な権限 | Slackワークスペースの**管理者権限**（アプリの追加ができる権限） |
| 所要時間 | 約15〜30分 |
| 必要なもの | ブラウザ、Slackワークスペースへのアクセス |

---

## セットアップ手順

### ステップ1：Slack Appを作成する

1. ブラウザで https://api.slack.com/apps を開く
2. Slackのアカウントでログイン
3. 右上の **「Create New App」** ボタンをクリック
4. **「From scratch」** を選択
5. 以下を入力：
   - **App Name**：`Claude Code MCP`（任意の名前でOK）
   - **Pick a workspace**：対象のSlackワークスペースを選択
6. **「Create App」** をクリック

### ステップ2：権限（OAuth Scopes）を設定する

1. 左メニューから **「OAuth & Permissions」** をクリック
2. ページを下にスクロールし、**「Scopes」** セクションを見つける
3. **「Bot Token Scopes」** の **「Add an OAuth Scope」** ボタンをクリック
4. 以下のスコープを**1つずつ**追加する：

| スコープ名 | 用途 |
|-----------|------|
| `channels:history` | チャンネルのメッセージ履歴を読む |
| `channels:read` | チャンネル情報を見る |
| `groups:history` | プライベートチャンネルの履歴を読む |
| `groups:read` | プライベートチャンネル情報を見る |
| `im:history` | DMの履歴を読む |
| `im:read` | DM情報を見る |
| `mpim:history` | グループDMの履歴を読む |
| `mpim:read` | グループDM情報を見る |
| `users:read` | ユーザー情報を見る |
| `files:read` | ファイル・画像を読み取る |

> **注意**：`chat:write`（メッセージ送信）は意図的に含めていません。Claude Codeが勝手にSlackに投稿することを防ぐためです。必要になった場合は後から追加できます。

### ステップ3：アプリをワークスペースにインストールする

1. 同じ **「OAuth & Permissions」** ページの上部にある **「Install to Workspace」** ボタンをクリック
2. 権限の確認画面が出るので **「許可する」** をクリック
3. インストール完了後、**「Bot User OAuth Token」** が表示される
4. `xoxb-` で始まるトークン文字列を**コピーして安全な場所に保存**する

> **重要**：このトークンはパスワードと同じです。他人に共有したり、公開の場に貼り付けないでください。

### ステップ4：Claude Codeに設定を追加する

ここから先は**Claude Codeを使う開発者**が行う作業です。以下の情報を開発者に渡してください：

- ステップ3で取得した **Bot User OAuth Token**（`xoxb-`で始まる文字列）

#### 開発者向け：設定方法

ターミナルで以下のコマンドを実行します（トークンは実際の値に置き換えてください）：

```bash
claude mcp add slack \
  -e SLACK_MCP_XOXB_TOKEN=xoxb-ここに実際のトークンを貼る \
  -- npx -y slack-mcp-server@latest --transport stdio
```

または、プロジェクトの `.mcp.json` ファイルに以下を追加します：

```json
{
  "mcpServers": {
    "slack": {
      "command": "npx",
      "args": ["-y", "slack-mcp-server@latest", "--transport", "stdio"],
      "env": {
        "SLACK_MCP_XOXB_TOKEN": "xoxb-ここに実際のトークンを貼る"
      }
    }
  }
}
```

> **注意**：`.mcp.json` をGitなどで共有する場合、トークンを直接書かず環境変数を使ってください。

### ステップ5：動作確認

1. Claude Codeを再起動する
2. 「Slackの #general チャンネルの最新メッセージを見せて」などと指示する
3. Slackのメッセージが表示されれば成功

---

## ボットをチャンネルに招待する

Claude Codeがメッセージを読めるのは、**ボットが参加しているチャンネルのみ**です。

読み取りたいチャンネルで以下を入力してください：

```
/invite @Claude Code MCP
```

（アプリ名を変更した場合はその名前を使用）

---

## セキュリティについて

| 項目 | 説明 |
|------|------|
| 読み取り範囲 | ボットが招待されたチャンネルのみ |
| 書き込み | デフォルトでは**無効**（AIがSlackに投稿することはない） |
| トークン管理 | トークンは定期的に再生成することを推奨 |
| 削除方法 | https://api.slack.com/apps からアプリを削除すればすべての連携が解除される |

---

## トラブルシューティング

| 症状 | 対処法 |
|------|--------|
| Claude CodeでSlackのツールが表示されない | Claude Codeを再起動する。トークンが正しいか確認する |
| 「Invalid token」エラー | トークンが `xoxb-` で始まっているか、途中で切れていないか確認する |
| 特定のチャンネルが読めない | そのチャンネルにボットを `/invite` で招待する |
| 画像が読めない | `files:read` スコープが追加されているか確認する |

---

## 参考リンク

- Slack MCP Server（使用するツール）：https://github.com/korotovsky/slack-mcp-server
- Slack API アプリ管理画面：https://api.slack.com/apps
- Claude Code MCP設定ドキュメント：https://docs.anthropic.com/en/docs/claude-code/mcp
