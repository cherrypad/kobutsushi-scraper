"""
掘り出し物検出（実データ版）

メルカリ出品を取得し、相場（中央値）より安い掘り出し物を検出
相場より安く仕入れて再出品 or 他プラットフォームで売却して利益を得る
"""

from typing import Dict, Any
from backend.scrapers.playwright_mercari import PlaywrightMercariScraper
from backend.api.market_real import calculate_market_price, filter_relevant_products
from backend.utils import get_logger

logger = get_logger(__name__)


async def find_deals(
    keyword: str,
    target_profit: float = 20000,
    sales_fee_percent: float = 10.0,
    budget_max: float = 300000,
    min_item_price: float = 5000,
    max_items: int = 60,
) -> Dict[str, Any]:
    """
    メルカリの掘り出し物を検出

    Args:
        keyword: 検索キーワード
        target_profit: 目標利益（円）
        sales_fee_percent: 売却手数料+送料（%）
        budget_max: 仕入予算上限
        min_item_price: 対象最低価格（小物除外）
        max_items: 取得件数

    Returns:
        検索・分析結果
    """
    logger.info(f"掘り出し物検索開始: {keyword}")

    # メルカリ出品を取得（実データ）
    mercari = PlaywrightMercariScraper()
    all_items = await mercari.search(keyword, max_items=max_items)

    # 関連商品のみフィルタ（小物・無関係品を除外）
    relevant = filter_relevant_products(
        all_items, keyword, min_price=min_item_price
    )

    logger.info(
        f"取得: 全{len(all_items)}件 → 関連{len(relevant)}件"
    )

    if len(relevant) < 2:
        return {
            "keyword": keyword,
            "error": "十分な出品データが取得できませんでした",
            "raw_count": len(all_items),
            "relevant_count": len(relevant),
        }

    # 相場計算（中央値ベース、外れ値除去）
    market = calculate_market_price(relevant)
    median = market["median_price"]

    # 手数料後の手取り
    net_sale = median * (1 - sales_fee_percent / 100)

    logger.info(
        f"相場中央値: ¥{median:,.0f} / 手取り: ¥{net_sale:,.0f}"
    )

    # 各出品の利益を計算（この価格で仕入れて相場で売った場合）
    deals = []
    for item in relevant:
        purchase_price = item.price

        if purchase_price > budget_max:
            continue

        # この出品を買って相場中央値で売った場合の利益
        profit = net_sale - purchase_price
        profit_margin = (profit / median) * 100 if median > 0 else 0
        discount_from_median = (
            (median - purchase_price) / median * 100 if median > 0 else 0
        )

        deals.append({
            "title": item.title,
            "purchase_price": round(purchase_price, 0),
            "market_median": round(median, 0),
            "net_sale_price": round(net_sale, 0),
            "profit": round(profit, 0),
            "profit_margin_percent": round(profit_margin, 1),
            "discount_from_median_percent": round(discount_from_median, 1),
            "meets_target": profit >= target_profit,
            "buy_url": item.url,
        })

    # 利益でソート
    deals.sort(key=lambda x: x["profit"], reverse=True)

    target_met = [d for d in deals if d["meets_target"]]

    return {
        "keyword": keyword,
        "market": {
            "median": median,
            "avg": market["avg_price"],
            "min": market["min_price"],
            "max": market["max_price"],
            "sample_size": market["sample_size"],
            "source": "メルカリ出品中",
        },
        "sales_fee_percent": sales_fee_percent,
        "target_profit": target_profit,
        "net_sale_price": round(net_sale, 0),
        "total_listings": len(deals),
        "target_met_count": len(target_met),
        "deals": deals,
        "deals_target_met": target_met,
    }
