"""
MCP ツールの統合テスト
"""

import pytest
import asyncio
from backend.mcp_server import MCPServer


@pytest.mark.asyncio
async def test_search_tool():
    """search() ツールのテスト"""
    server = MCPServer()

    result = await server.handle_tool_call(
        "search",
        {
            "keyword": "MacBook Pro",
            "product_type": "PC",
            "budget_range": [50000, 200000],
        },
    )

    assert result["success"] is True
    assert "data" in result
    assert "total_count" in result["data"]
    assert "items" in result["data"]
    assert "summary" in result["data"]


@pytest.mark.asyncio
async def test_get_market_price_tool():
    """get_market_price() ツールのテスト"""
    server = MCPServer()

    result = await server.handle_tool_call(
        "get_market_price",
        {
            "product_name": "MacBook Pro",
            "product_type": "PC",
        },
    )

    assert result["success"] is True
    assert "data" in result
    assert "avg_price" in result["data"]
    assert result["data"]["avg_price"] > 0


@pytest.mark.asyncio
async def test_analyze_tool():
    """analyze() ツールのテスト"""
    server = MCPServer()

    products = [
        {
            "id": "test_1",
            "title": "MacBook Pro 2023",
            "price": 100000,
            "site": "メルカリ",
            "condition": "美品",
        },
        {
            "id": "test_2",
            "title": "Dell XPS",
            "price": 60000,
            "site": "じゃんぱら",
            "condition": "良品",
        },
    ]

    result = await server.handle_tool_call(
        "analyze",
        {
            "products": products,
            "include_metrics": ["profit_margin", "roi", "feasibility"],
        },
    )

    assert result["success"] is True
    assert "data" in result
    assert "results" in result["data"]
    assert len(result["data"]["results"]) > 0


@pytest.mark.asyncio
async def test_recommend_tool():
    """recommend() ツールのテスト"""
    server = MCPServer()

    products = [
        {
            "id": "test_1",
            "title": "MacBook Pro 2023",
            "price": 100000,
            "site": "メルカリ",
            "condition": "美品",
        },
        {
            "id": "test_2",
            "title": "Dell XPS",
            "price": 60000,
            "site": "じゃんぱら",
            "condition": "良品",
        },
    ]

    result = await server.handle_tool_call(
        "recommend",
        {
            "profit_min": 10,
            "price_discount_min": 20,
            "product_type": "PC",
            "limit": 5,
            "products": products,
        },
    )

    assert result["success"] is True
    assert "data" in result
    assert "recommendations" in result["data"]


@pytest.mark.asyncio
async def test_trending_tool():
    """trending() ツールのテスト"""
    server = MCPServer()

    result = await server.handle_tool_call(
        "trending",
        {
            "product_type": "PC",
            "days": 30,
            "metric": "avg_price",
        },
    )

    assert result["success"] is True
    assert "data" in result
    assert "trend_data" in result["data"]
    assert "summary" in result["data"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
