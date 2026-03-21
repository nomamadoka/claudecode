"""
コードレビューエージェント - ファイル操作ツール付きの実用的なエージェント

指定ディレクトリのコードを読み取り、レビューコメントを生成する
実用的なエージェントのサンプルです。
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


async def run_code_review(target_path: str) -> None:
    """コードレビューエージェントを実行"""
    options = ClaudeAgentOptions(
        model="claude-sonnet-4-6",
        max_turns=15,
        max_budget_usd=1.00,
        allowed_tools=["Read", "Glob", "Grep"],
        permission_mode="acceptEdits",
        system_prompt=(
            "あなたは経験豊富なシニアエンジニアです。\n"
            "コードレビューを行い、以下の観点でフィードバックしてください:\n"
            "- バグや潜在的な問題\n"
            "- セキュリティ上の懸念\n"
            "- パフォーマンスの改善点\n"
            "- コードの可読性・保守性\n"
            "- ベストプラクティスへの準拠\n\n"
            "日本語で回答してください。"
        ),
    )

    prompt = (
        f"以下のパスにあるPythonファイルをレビューしてください: {target_path}\n\n"
        "まずGlobでファイルを探し、各ファイルをReadで読み取ってから、"
        "包括的なレビューコメントを提供してください。"
    )

    print(f"🔍 コードレビュー対象: {target_path}\n")
    print("=" * 60)

    async for message in query(prompt=prompt, options=options):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock):
                    print(f"\n{block.text}")
                elif isinstance(block, ToolUseBlock):
                    print(f"\n   🔧 {block.name}: {block.input.get('pattern', block.input.get('file_path', ''))}")

        elif isinstance(message, ResultMessage):
            print("\n" + "=" * 60)
            if message.subtype == "success":
                print("✅ レビュー完了")
            else:
                print(f"⚠️ 終了理由: {message.subtype}")
            if message.total_cost_usd:
                print(f"💰 コスト: ${message.total_cost_usd:.4f}")


def main():
    target = sys.argv[1] if len(sys.argv) > 1 else "."
    asyncio.run(run_code_review(target))


if __name__ == "__main__":
    main()
