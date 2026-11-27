"""
アービトラージ検索（実データ版）

ヤフオクで仕入れ → メルカリで売却 の利益機会を検出
両プラットフォームとも実スクレイピングで実データを取得
"""

from typing import Dict, Any, List
from backend.scrapers.playwright_mercari import PlaywrightMercariScraper
from backend.scrapers.playwright_yahoo import PlaywrightYahooScraper
from backend.api.market_real import calculate_market_price, filter_relevant_products
from backend.utils import get_logger

logger = get_logger(__name__)


async def find_arbitrage(
    keyword: str,
    target_profit: float = 20000,
    sales_fee_percent: float = 10.0,
    budget_max: float = 300000,
    min_item_price: float = 5000,
) -> Dict[str, Any]:
    """
    アービトラージ機会を検出

    Args:
        keyword: 検索キーワード
        target_profit: 目標利益（円）
        sales_fee_percent: メルカリ手数料+送料（%）
        budget_max: 仕入予算上限
        min_item_price: 対象最低価格（小物除外）

    Returns:
        検索・分析結果
    """
    logger.info(f"アービトラージ検索開始: {keyword}")

    # Step 1: メルカリで売却相場を取得（実データ）
    mercari = PlaywrightMercariScraper()
    mercari_items = await mercari.search(keyword, max_items=40)

    # 関連商品のみフィルタ
    mercari_relevant = filter_relevant_products(
        mercari_items, keyword, min_price=min_item_price
    )

    # 相場計算（中央値ベース）
    market = calculate_market_price(mercari_relevant)
    market_median = market["median_price"]

    logger.info(
        f"メルカリ相場: 中央値¥{market_median:,.0f} "
        f"(有効サンプル{market['sample_size']}件)"
    )

    if market_median <= 0:
        return {
            "keyword": keyword,
            "error": "メルカリで相場を取得できませんでした",
            "mercari_sample": len(mercari_relevant),
        }

    # Step 2: ヤフオクで仕入れ候補を取得（実データ）
    yahoo = PlaywrightYahooScraper()
    yahoo_items = await yahoo.search(keyword, max_items=40)

    yahoo_relevant = filter_relevant_products(
        yahoo_items, keyword, min_price=min_item_price
    )

    logger.info(f"ヤフオク仕入候補: {len(yahoo_relevant)}件")

    # Step 3: 利益計算
    # メルカリ手数料後の手取り
    net_sale = market_median * (1 - sales_fee_percent / 100)

    opportunities = []
    for item in yahoo_relevant:
        purchase_price = item.price

        # 予算オーバーは除外
        if purchase_price > budget_max:
            continue

        profit = net_sale - purchase_price
        profit_margin = (profit / market_median) * 100 if market_median > 0 else 0

        opportunities.append({
            "title": item.title,
            "source_site": item.site_name,
            "purchase_price": round(purchase_price, 0),
            "market_median": round(market_median, 0),
            "net_sale_price": round(net_sale, 0),
            "profit": round(profit, 0),
            "profit_margin_percent": round(profit_margin, 1),
            "meets_target": profit >= target_profit,
            "buy_url": item.url,
        })

    # 利益でソート
    opportunities.sort(key=lambda x: x["profit"], reverse=True)

    # 目標達成分
    target_met = [o for o in opportunities if o["meets_target"]]

    return {
        "keyword": keyword,
        "market": {
            "median": market_median,
            "avg": market["avg_price"],
            "min": market["min_price"],
            "max": market["max_price"],
            "sample_size": market["sample_size"],
            "source": "メルカリ出品中",
        },
        "sales_fee_percent": sales_fee_percent,
        "target_profit": target_profit,
        "net_sale_price": round(net_sale, 0),
        "total_candidates": len(opportunities),
        "target_met_count": len(target_met),
        "opportunities": opportunities,
        "opportunities_target_met": target_met,
    }
