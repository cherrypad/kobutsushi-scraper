"""
MCP (Model Context Protocol) サーバー

Claude Code からの横断検索ツール呼び出しを処理。
メルカリ相場を基準に、ヤフオク・ラクマから利益が出る仕入れ候補を返す。
"""

import json
import asyncio
import sys
from typing import Any, Dict

from backend.api.cross_search import cross_search, SOURCE_SCRAPERS
from backend.utils import get_logger

logger = get_logger(__name__)


class MCPServer:
    """MCP サーバーメイン"""

    def __init__(self):
        self.tools = {
            "cross_search": self._tool_cross_search,
        }

    async def handle_tool_call(
        self, tool_name: str, params: Dict[str, Any]
    ) -> Dict[str, Any]:
        """ツール呼び出しを処理"""
        if tool_name not in self.tools:
            return {"error": f"Unknown tool: {tool_name}"}
        try:
            logger.info(f"Tool call: {tool_name}")
            result = await self.tools[tool_name](params)
            return {"success": True, "data": result}
        except Exception as e:
            logger.error(f"Tool error: {tool_name} - {e}")
            return {"error": str(e)}

    async def _tool_cross_search(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        横断検索ツール

        params:
            keyword (str, 必須): 検索キーワード（機種名・型番）
            target_profit (float): 目標利益（円、デフォルト5000）
            sales_fee_percent (float): 手数料+送料（%、デフォルト10）
            budget_max (float): 予算上限（円、デフォルト300000）
            min_item_price (float): 対象最低価格（円、デフォルト5000）
            sources (list): 仕入れ元サイト（デフォルト全部）
        """
        keyword = params.get("keyword")
        if not keyword:
            raise ValueError("keyword is required")

        return await cross_search(
            keyword=keyword,
            target_profit=float(params.get("target_profit", 5000)),
            sales_fee_percent=float(params.get("sales_fee_percent", 10)),
            budget_max=float(params.get("budget_max", 300000)),
            min_item_price=float(params.get("min_item_price", 5000)),
            sources=params.get("sources"),
        )


async def main():
    """MCP サーバー起動（stdin/stdout JSON-RPC）"""
    server = MCPServer()
    print("古物商スクレイパー MCP サーバー起動", file=sys.stderr)
    print(f"仕入れ元: {', '.join(SOURCE_SCRAPERS.keys())}", file=sys.stderr)
    print("tool: cross_search", file=sys.stderr)

    while True:
        try:
            line = sys.stdin.readline()
            if not line:
                break
            message = json.loads(line)
            result = await server.handle_tool_call(
                message.get("tool"), message.get("params", {})
            )
            print(json.dumps(result, ensure_ascii=False))
        except json.JSONDecodeError:
            print(json.dumps({"error": "Invalid JSON"}), file=sys.stderr)
        except Exception as e:
            print(json.dumps({"error": str(e)}, ensure_ascii=False), file=sys.stderr)


if __name__ == "__main__":
    asyncio.run(main())
