"""
チャットエージェント - 対話型のエージェント

ClaudeSDKClient を使って、マルチターンの対話を維持するサンプルです。
セッションが保持されるため、前の会話の文脈を踏まえた応答が可能です。
"""

import asyncio
import sys

from claude_agent_sdk import (
    AssistantMessage,
    ResultMessage,
    ClaudeSDKClient,
    ClaudeAgentOptions,
    TextBlock,
    ToolUseBlock,
)


async def run_chat_agent() -> None:
    """対話型エージェントを実行"""
    options = ClaudeAgentOptions(
        model="claude-sonnet-4-6",
        max_turns=5,
        max_budget_usd=2.00,
        allowed_tools=["Read", "Glob", "Grep"],
        system_prompt=(
            "あなたは親切なAIアシスタントです。日本語で回答してください。"
            "コードに関する質問には、利用可能なツールを使って実際のファイルを確認してから回答してください。"
        ),
    )

    print("🤖 Claude チャットエージェント")
    print("   'quit' または 'exit' で終了します")
    print("=" * 60)

    async with ClaudeSDKClient(options=options) as client:
        while True:
            try:
                user_input = input("\n👤 あなた: ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\n👋 終了します")
                break

            if user_input.lower() in ("quit", "exit", "q"):
                print("👋 終了します")
                break

            if not user_input:
                continue

            await client.query(user_input)

            async for message in client.receive_response():
                if isinstance(message, AssistantMessage):
                    for block in message.content:
                        if isinstance(block, TextBlock):
                            print(f"\n🤖 Claude: {block.text}")
                        elif isinstance(block, ToolUseBlock):
                            print(f"\n   🔧 {block.name} を実行中...")

                elif isinstance(message, ResultMessage):
                    if message.subtype != "success":
                        print(f"\n   ⚠️ {message.subtype}")
                    if message.total_cost_usd:
                        print(f"   💰 累計コスト: ${message.total_cost_usd:.4f}")


def main():
    asyncio.run(run_chat_agent())


if __name__ == "__main__":
    main()
