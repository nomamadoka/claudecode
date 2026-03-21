# Claude Agent SDK サンプルプロジェクト

Claude Agent SDK を使ったエージェント機能のサンプル集です。

## セットアップ

```bash
# 仮想環境の作成と依存関係のインストール
python3 -m venv .venv
source .venv/bin/activate
pip install -e .

# APIキーの設定
cp .env.example .env
# .env を編集して ANTHROPIC_API_KEY を設定
```

## サンプル一覧

### 1. シンプルエージェント (`agents/simple_agent.py`)

`query()` を使った最も基本的なエージェント。単発のタスクを実行します。

```bash
python -m agents.simple_agent "FizzBuzzを実装してください"
```

### 2. ツールエージェント (`agents/tool_agent.py`)

カスタムツール（MCP サーバー）を定義し、エージェントが自律的にツールを使うサンプル。

- `get_current_time` - 現在時刻の取得
- `calculate` - 数式の計算
- `roll_dice` - サイコロを振る
- `search_knowledge` - ナレッジベース検索

```bash
python -m agents.tool_agent
```

### 3. チャットエージェント (`agents/chat_agent.py`)

`ClaudeSDKClient` を使ったマルチターン対話エージェント。セッションを維持し、文脈を踏まえた会話が可能です。

```bash
python -m agents.chat_agent
```

### 4. コードレビューエージェント (`agents/code_review_agent.py`)

ファイル操作ツール（Read, Glob, Grep）を使って、指定パスのコードをレビューする実用的なエージェント。

```bash
python -m agents.code_review_agent ./agents
```

## 主要コンセプト

| 概念 | 説明 |
|------|------|
| `query()` | 単発タスク実行。毎回新しいセッションを作成 |
| `ClaudeSDKClient` | マルチターン対話。セッションを維持 |
| `ClaudeAgentOptions` | モデル、ツール、予算等の設定 |
| `@tool` + `create_sdk_mcp_server` | カスタムツールの定義と登録 |
| `allowed_tools` | 事前承認するツールのリスト |
| `max_turns` / `max_budget_usd` | エージェントの実行制限 |
