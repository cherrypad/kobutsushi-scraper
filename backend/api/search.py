"""
search() MCP ツール実装

複数の買取・フリマサイトからキーワードで商品を検索
"""

import asyncio
from typing import List, Optional, Tuple, Dict, Any
from pydantic import BaseModel
from backend.scrapers.base import Product
from backend.scrapers.mercari import MercariScraper
from backend.scrapers.janpara import JanparaScraper
from backend.utils import get_logger

logger = get_logger(__name__)


class SearchRequest(BaseModel):
    """検索リクエスト"""

    keyword: str
    product_type: str = "PC"  # PC, Smartphone, Camera
    budget_range: Optional[Tuple[float, float]] = None
    sites: Optional[List[str]] = None


class SearchResult(BaseModel):
    """検索結果"""

    total_count: int
    items: List[Dict[str, Any]]
    summary: Dict[str, int]  # {site_name: count, ...}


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

    scrapers_to_use = _get_scrapers(sites)

    # 複数スクレイパーを並列実行
    results = await asyncio.gather(
        *[scraper.search(keyword) for scraper in scrapers_to_use],
        return_exceptions=True,
    )

    # 結果を集約
    all_products: List[Product] = []
    summary: Dict[str, int] = {}

    for scraper, result in zip(scrapers_to_use, results):
        if isinstance(result, Exception):
            logger.error(f"{scraper.site_name} エラー: {result}")
            continue

        products = result
        summary[scraper.site_name] = len(products)

        # 予算範囲でフィルタ
        if budget_range:
            min_budget, max_budget = budget_range
            products = [
                p for p in products
                if min_budget <= p.price <= max_budget
            ]

        all_products.extend(products)

    # 価格でソート（安い順）
    all_products.sort(key=lambda p: p.price)

    # 辞書形式に変換
    items = [
        {
            "id": p.id,
            "title": p.title,
            "price": p.price,
            "site": p.site_name,
            "url": p.url,
            "condition": p.condition,
        }
        for p in all_products
    ]

    return SearchResult(
        total_count=len(all_products),
        items=items,
        summary=summary,
    )


def _get_scrapers(sites: Optional[List[str]] = None) -> List[Any]:
    """
    利用可能なスクレイパーを取得（実スクレイピング版）

    Args:
        sites: サイト名リスト（Noneはすべて）

    Returns:
        ProductScraper インスタンスのリスト
    """
    # 実スクレイピング版を使用
    from backend.scrapers.real_mercari import RealMercariScraper

    scrapers = [
        RealMercariScraper(),  # 実スクレイピング版
        JanparaScraper(),      # じゃんぱら（リアルタイム対応版）
    ]

    # サイト指定がある場合はフィルタ
    if sites:
        scrapers = [s for s in scrapers if s.site_name in sites]

    return scrapers
