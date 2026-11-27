"""
MCP (Model Context Protocol) サーバー実装

Claude Code からのツール呼び出しを処理
"""

import json
import asyncio
import sys
from typing import Any, Dict, List

# MCP server library
# Note: MCPサーバーの実装パターンについては、
# Anthropic の公式ドキュメントを参照


class MCPServer:
    """MCP サーバーメイン"""

    def __init__(self):
        self.tools = {
            "search": self._tool_search,
            "get_market_price": self._tool_get_market_price,
            "analyze": self._tool_analyze,
            "recommend": self._tool_recommend,
            "trending": self._tool_trending,
        }

    async def handle_tool_call(self, tool_name: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        ツール呼び出しを処理

        Args:
            tool_name: ツール名
            params: パラメータ辞書

        Returns:
            実行結果
        """
        if tool_name not in self.tools:
            return {"error": f"Unknown tool: {tool_name}"}

        try:
            result = await self.tools[tool_name](params)
            return {"success": True, "data": result}
        except Exception as e:
            return {"error": str(e)}

    async def _tool_search(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        search() ツール実装
        """
        from backend.api.search import search, SearchRequest

        try:
            keyword = params.get("keyword")
            product_type = params.get("product_type", "PC")
            budget_range = params.get("budget_range")
            sites = params.get("sites")

            result = await search(
                keyword=keyword,
                product_type=product_type,
                budget_range=budget_range,
                sites=sites,
            )

            return {
                "total_count": result.total_count,
                "items": [item.dict() for item in result.items] if result.items else [],
                "summary": result.summary,
            }
        except Exception as e:
            raise ValueError(f"Search failed: {str(e)}")

    async def _tool_get_market_price(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        get_market_price() ツール実装
        """
        # TODO: メルカリ相場を取得
        product_name = params.get("product_name")
        product_type = params.get("product_type", "PC")

        return {
            "product_name": product_name,
            "product_type": product_type,
            "avg_price": None,  # TODO: DB から取得
            "source": "mercari",
        }

    async def _tool_analyze(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        analyze() ツール実装
        """
        # TODO: 利益率・リスク分析
        product_ids = params.get("product_ids", [])

        return {
            "analyzed_count": len(product_ids),
            "analysis": [],
        }

    async def _tool_recommend(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        recommend() ツール実装
        """
        # TODO: 販売対象物推奨
        profit_min = params.get("profit_min", 10)
        price_discount_min = params.get("price_discount_min", 20)
        product_type = params.get("product_type", "PC")

        return {
            "recommendations": [],
            "criteria": {
                "profit_min": profit_min,
                "price_discount_min": price_discount_min,
                "product_type": product_type,
            },
        }

    async def _tool_trending(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        trending() ツール実装
        """
        # TODO: 市場トレンド分析
        product_type = params.get("product_type", "PC")
        days = params.get("days", 30)

        return {
            "product_type": product_type,
            "period_days": days,
            "trend_data": [],
        }


async def main():
    """
    MCP サーバーを起動

    本実装では、stdio を通じて JSON-RPC でリクエストを受け取ります
    """
    server = MCPServer()

    print("🚀 MCP Server started", file=sys.stderr)
    print("古物商スクレイパー MCP サーバーが起動しました", file=sys.stderr)

    # TODO: stdio-based JSON-RPC サーバーの実装
    # MCPの公式実装に従う

    while True:
        try:
            line = sys.stdin.readline()
            if not line:
                break

            message = json.loads(line)
            tool_name = message.get("tool")
            params = message.get("params", {})

            result = await server.handle_tool_call(tool_name, params)
            print(json.dumps(result))
        except json.JSONDecodeError:
            print(json.dumps({"error": "Invalid JSON"}))
        except Exception as e:
            print(json.dumps({"error": str(e)}), file=sys.stderr)


if __name__ == "__main__":
    asyncio.run(main())
