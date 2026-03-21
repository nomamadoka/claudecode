"""
ツールエージェント - カスタムツール付きのエージェント

MCPサーバーとしてカスタムツールを定義し、
エージェントがそれらを自律的に使えるようにするサンプルです。
"""

import asyncio
import json
import random
from datetime import datetime, timezone
from typing import Any

from claude_agent_sdk import (
    AssistantMessage,
    ResultMessage,
    ClaudeAgentOptions,
    TextBlock,
    ToolUseBlock,
    query,
    tool,
    create_sdk_mcp_server,
)


# --- カスタムツール定義 ---


@tool(
    "get_current_time",
    "現在の日時を取得します",
    {},
)
async def get_current_time(args: dict[str, Any]) -> dict[str, Any]:
    now = datetime.now(timezone.utc).isoformat()
    return {"content": [{"type": "text", "text": f"現在時刻 (UTC): {now}"}]}


@tool(
    "calculate",
    "数式を計算します。四則演算と累乗に対応しています。",
    {
        "expression": str,
    },
)
async def calculate(args: dict[str, Any]) -> dict[str, Any]:
    expression = args["expression"]
    # 安全な数式評価（限定的な演算子のみ許可）
    allowed_chars = set("0123456789+-*/().** ")
    if not all(c in allowed_chars for c in expression):
        return {
            "content": [{"type": "text", "text": "エラー: 許可されていない文字が含まれています"}],
            "isError": True,
        }
    try:
        result = eval(expression)  # noqa: S307 - 入力を制限済み
        return {"content": [{"type": "text", "text": f"{expression} = {result}"}]}
    except Exception as e:
        return {
            "content": [{"type": "text", "text": f"計算エラー: {e}"}],
            "isError": True,
        }


@tool(
    "roll_dice",
    "サイコロを振ります",
    {
        "sides": int,
        "count": int,
    },
)
async def roll_dice(args: dict[str, Any]) -> dict[str, Any]:
    sides = args.get("sides", 6)
    count = args.get("count", 1)
    results = [random.randint(1, sides) for _ in range(count)]
    total = sum(results)
    return {
        "content": [
            {
                "type": "text",
                "text": json.dumps(
                    {"results": results, "total": total},
                    ensure_ascii=False,
                ),
            }
        ]
    }


@tool(
    "search_knowledge",
    "内部ナレッジベースを検索します",
    {
        "query": str,
    },
)
async def search_knowledge(args: dict[str, Any]) -> dict[str, Any]:
    """サンプル用のモックナレッジベース"""
    knowledge_base = {
        "python": "Pythonは1991年にGuido van Rossumが開発した汎用プログラミング言語です。",
        "agent": "AIエージェントは、環境を認識し自律的に行動するシステムです。",
        "claude": "ClaudeはAnthropicが開発したAIアシスタントです。",
        "mcp": "Model Context Protocol (MCP) はAIモデルとツールを接続するオープンプロトコルです。",
    }
    query_lower = args["query"].lower()
    results = [
        v for k, v in knowledge_base.items() if k in query_lower
    ]
    if results:
        return {"content": [{"type": "text", "text": "\n".join(results)}]}
    return {"content": [{"type": "text", "text": "該当する情報が見つかりませんでした。"}]}


# --- MCPサーバーの作成 ---

custom_tools_server = create_sdk_mcp_server(
    name="custom-tools",
    version="1.0.0",
    tools=[get_current_time, calculate, roll_dice, search_knowledge],
)


async def run_tool_agent(prompt: str) -> None:
    """カスタムツール付きエージェントを実行"""
    options = ClaudeAgentOptions(
        model="claude-sonnet-4-6",
        max_turns=10,
        max_budget_usd=1.00,
        mcp_servers={"custom-tools": custom_tools_server},
        allowed_tools=[
            "mcp__custom-tools__get_current_time",
            "mcp__custom-tools__calculate",
            "mcp__custom-tools__roll_dice",
            "mcp__custom-tools__search_knowledge",
        ],
        system_prompt=(
            "あなたは便利なアシスタントです。"
            "利用可能なツールを積極的に活用して、ユーザーの質問に答えてください。"
            "日本語で回答してください。"
        ),
    )

    print(f"📝 プロンプト: {prompt}\n")
    print("=" * 60)

    async for message in query(prompt=prompt, options=options):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock):
                    print(f"\n{block.text}")
                elif isinstance(block, ToolUseBlock):
                    print(f"\n🔧 ツール: {block.name}")
                    print(f"   入力: {json.dumps(block.input, ensure_ascii=False)}")

        elif isinstance(message, ResultMessage):
            print("\n" + "=" * 60)
            if message.subtype == "success":
                print("✅ 完了")
            else:
                print(f"⚠️ 終了理由: {message.subtype}")
            if message.total_cost_usd:
                print(f"💰 コスト: ${message.total_cost_usd:.4f}")


def main():
    prompt = (
        "以下のことを順番にやってください:\n"
        "1. 現在の時刻を確認\n"
        "2. サイコロを3個振る\n"
        "3. 出た目の合計の二乗を計算\n"
        "4. Claudeについてナレッジベースを検索"
    )
    asyncio.run(run_tool_agent(prompt))


if __name__ == "__main__":
    main()
