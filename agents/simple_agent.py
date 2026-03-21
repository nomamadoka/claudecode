"""
シンプルエージェント - 基本的な一問一答のエージェント

Claude Agent SDKの最もシンプルな使い方を示すサンプルです。
query() を使って単発のタスクを実行します。
"""

import asyncio
import sys

from claude_agent_sdk import (
    AssistantMessage,
    ResultMessage,
    ClaudeAgentOptions,
    TextBlock,
    ToolUseBlock,
    query,
)


async def run_simple_agent(prompt: str) -> None:
    """単発のプロンプトを実行するシンプルなエージェント"""
    options = ClaudeAgentOptions(
        model="claude-sonnet-4-6",
        max_turns=5,
        max_budget_usd=0.50,
    )

    print(f"📝 プロンプト: {prompt}\n")
    print("=" * 60)

    async for message in query(prompt=prompt, options=options):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock):
                    print(f"\n{block.text}")
                elif isinstance(block, ToolUseBlock):
                    print(f"\n🔧 ツール実行: {block.name}")

        elif isinstance(message, ResultMessage):
            print("\n" + "=" * 60)
            if message.subtype == "success":
                print("✅ 完了")
            else:
                print(f"⚠️ 終了理由: {message.subtype}")

            if message.total_cost_usd:
                print(f"💰 コスト: ${message.total_cost_usd:.4f}")


def main():
    prompt = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "Pythonで素数を判定する関数を書いてください"
    asyncio.run(run_simple_agent(prompt))


if __name__ == "__main__":
    main()
