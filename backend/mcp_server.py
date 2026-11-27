"""
MCP (Model Context Protocol) サーバー実装

Claude Code からのツール呼び出しを処理
"""

import json
import asyncio
import sys
from typing import Any, Dict

from backend.api.search import search
from backend.api.market import get_market_price
from backend.api.analyze import analyze
from backend.api.recommend import recommend
from backend.api.trending import trending
from backend.utils import get_logger

logger = get_logger(__name__)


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

    async def handle_tool_call(
        self, tool_name: str, params: Dict[str, Any]
    ) -> Dict[str, Any]:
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
            logger.info(f"🔧 Tool call: {tool_name}")
            result = await self.tools[tool_name](params)
            return {"success": True, "data": result}
        except Exception as e:
            logger.error(f"Tool error: {tool_name} - {e}")
            return {"error": str(e)}

    async def _tool_search(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """search() ツール実装"""
        try:
            keyword = params.get("keyword")
            product_type = params.get("product_type", "PC")
            budget_range = params.get("budget_range")
            sites = params.get("sites")

            if not keyword:
                raise ValueError("keyword is required")

            result = await search(
                keyword=keyword,
                product_type=product_type,
                budget_range=tuple(budget_range) if budget_range else None,
                sites=sites,
            )

            return {
                "total_count": result.total_count,
                "items": result.items,
                "summary": result.summary,
            }
        except Exception as e:
            raise ValueError(f"Search failed: {str(e)}")

    async def _tool_get_market_price(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """get_market_price() ツール実装"""
        try:
            product_name = params.get("product_name")
            product_type = params.get("product_type", "PC")
            source_site = params.get("source_site", "mercari")

            if not product_name:
                raise ValueError("product_name is required")

            result = await get_market_price(
                product_name=product_name,
                product_type=product_type,
                source_site=source_site,
            )

            return result
        except Exception as e:
            raise ValueError(f"Market price fetch failed: {str(e)}")

    async def _tool_analyze(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """analyze() ツール実装"""
        try:
            products = params.get("products", [])
            include_metrics = params.get("include_metrics")
            sales_fee_percent = float(params.get("sales_fee_percent", 10.0))
            target_profit = float(params.get("target_profit", 0))

            if not products:
                raise ValueError("products is required")

            result = await analyze(
                products=products,
                include_metrics=include_metrics,
                sales_fee_percent=sales_fee_percent,
                target_profit=target_profit,
            )

            return result
        except Exception as e:
            raise ValueError(f"Analysis failed: {str(e)}")

    async def _tool_recommend(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """recommend() ツール実装"""
        try:
            keyword = params.get("keyword")
            profit_min = float(params.get("profit_min", 10))
            price_discount_min = float(params.get("price_discount_min", 20))
            product_type = params.get("product_type", "PC")
            condition = params.get("condition")
            limit = int(params.get("limit", 5))
            products = params.get("products", [])

            result = await recommend(
                keyword=keyword,
                profit_min=profit_min,
                price_discount_min=price_discount_min,
                product_type=product_type,
                condition=condition,
                limit=limit,
                products=products,
            )

            return result
        except Exception as e:
            raise ValueError(f"Recommendation failed: {str(e)}")

    async def _tool_trending(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """trending() ツール実装"""
        try:
            product_type = params.get("product_type", "PC")
            days = int(params.get("days", 30))
            metric = params.get("metric", "avg_price")

            result = await trending(
                product_type=product_type,
                days=days,
                metric=metric,
            )

            return result
        except Exception as e:
            raise ValueError(f"Trending analysis failed: {str(e)}")


async def main():
    """
    MCP サーバーを起動（シンプルな stdin/stdout JSON-RPC）
    """
    server = MCPServer()

    print("🚀 MCP Server started", file=sys.stderr)
    print("古物商スクレイパー MCP サーバーが起動しました", file=sys.stderr)
    print("=== Available tools ===", file=sys.stderr)
    print("  - search", file=sys.stderr)
    print("  - get_market_price", file=sys.stderr)
    print("  - analyze", file=sys.stderr)
    print("  - recommend", file=sys.stderr)
    print("  - trending", file=sys.stderr)

    while True:
        try:
            line = sys.stdin.readline()
            if not line:
                break

            message = json.loads(line)
            tool_name = message.get("tool")
            params = message.get("params", {})

            result = await server.handle_tool_call(tool_name, params)
            print(json.dumps(result, ensure_ascii=False))

        except json.JSONDecodeError:
            error = {"error": "Invalid JSON"}
            print(json.dumps(error), file=sys.stderr)
        except Exception as e:
            error = {"error": str(e)}
            print(json.dumps(error, ensure_ascii=False), file=sys.stderr)


if __name__ == "__main__":
    asyncio.run(main())
