"""
search() MCP ツール実装

複数の買取・フリマサイトからキーワードで商品を検索
"""

import asyncio
from typing import List, Optional, Tuple
from pydantic import BaseModel
from backend.scrapers.base import Product


class SearchRequest(BaseModel):
    """検索リクエスト"""

    keyword: str
    product_type: str = "PC"  # PC, Smartphone, Camera
    budget_range: Optional[Tuple[float, float]] = None
    sites: Optional[List[str]] = None


class SearchResult(BaseModel):
    """検索結果"""

    total_count: int
    items: List[dict]
    summary: dict  # {site_name: count, ...}


async def search(
    keyword: str,
    product_type: str = "PC",
    budget_range: Optional[Tuple[float, float]] = None,
    sites: Optional[List[str]] = None,
) -> SearchResult:
    """
    複数サイトから並列検索

    Args:
        keyword: 検索キーワード
        product_type: 商品種別
        budget_range: 予算範囲 [min, max]
        sites: 対象サイト（Noneはすべて）

    Returns:
        SearchResult オブジェクト
    """

    # TODO: scrapers を初期化
    # scrapers_to_use = _get_scrapers(sites)

    # results = await asyncio.gather(
    #     *[scraper.search(keyword) for scraper in scrapers_to_use],
    #     return_exceptions=True
    # )

    # TODO: 結果を集約し、budget_range でフィルタ

    # 仮実装
    return SearchResult(
        total_count=0,
        items=[],
        summary={},
    )


def _get_scrapers(sites: Optional[List[str]] = None):
    """
    利用可能なスクレイパーを取得

    Args:
        sites: サイト名リスト（Noneはすべて）

    Returns:
        ProductScraper インスタンスのリスト
    """
    # TODO: プラグイン型で動的にロード
    return []
