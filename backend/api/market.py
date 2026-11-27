"""
get_market_price() と市場分析ツール実装

メルカリなどの市場相場を取得・キャッシュ
"""

from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from sqlalchemy import select, desc
from backend.db.models import MarketPrice
from backend.utils import get_logger

logger = get_logger(__name__)


async def get_market_price(
    product_name: str,
    product_type: str = "PC",
    source_site: str = "mercari",
) -> Dict[str, Any]:
    """
    市場相場を取得

    Args:
        product_name: 商品名
        product_type: 商品種別
        source_site: 相場のソース（メルカリなど）

    Returns:
        相場情報辞書
    """
    # TODO: DB から相場データを取得
    # キャッシュ内なら返す、なければスクレイピングして更新

    # 仮実装：ダミー相場
    mock_prices = {
        "MacBook Pro": 150000,
        "MacBook Air": 100000,
        "Dell XPS": 90000,
        "ThinkPad": 70000,
    }

    base_price = mock_prices.get(product_name, 100000)

    return {
        "product_name": product_name,
        "product_type": product_type,
        "avg_price": base_price,
        "min_price": base_price * 0.85,
        "max_price": base_price * 1.15,
        "median_price": base_price,
        "source_site": source_site,
        "data_age_hours": 24,
        "updated_at": datetime.utcnow().isoformat(),
    }


async def get_market_price_range(
    product_type: str = "PC",
) -> Dict[str, Any]:
    """
    商品種別ごとの相場範囲を取得

    Args:
        product_type: 商品種別

    Returns:
        相場統計情報
    """
    # TODO: DB から統計情報を取得

    return {
        "product_type": product_type,
        "avg_price": 100000,
        "price_range": {
            "min": 50000,
            "max": 200000,
            "median": 100000,
        },
        "sample_size": 1000,
    }


async def cache_market_price(
    product_name: str,
    product_type: str,
    avg_price: float,
    min_price: float,
    max_price: float,
    source_site: str = "mercari",
):
    """
    市場相場をキャッシュ

    Args:
        product_name: 商品名
        product_type: 商品種別
        avg_price: 平均価格
        min_price: 最低価格
        max_price: 最高価格
        source_site: データソース
    """
    # TODO: DB に相場データを保存
    logger.info(
        f"相場キャッシュ: {product_name} ¥{avg_price} ({product_type})"
    )
