"""
横断検索（実データ版）

メルカリで相場を取得 → 複数の仕入れサイトを横断検索 →
メルカリ相場より安く、目標利益が出る商品を検出
"""

import asyncio
from typing import Dict, Any, List
from backend.scrapers.base import Product
from backend.scrapers.playwright_mercari import PlaywrightMercariScraper
from backend.scrapers.playwright_yahoo import PlaywrightYahooScraper
from backend.scrapers.playwright_rakuma import PlaywrightRakumaScraper
from backend.api.market_real import calculate_market_price, filter_relevant_products
from backend.utils import get_logger

logger = get_logger(__name__)


# 仕入れ元スクレイパーの登録（メルカリは相場基準なので別扱い）
SOURCE_SCRAPERS = {
    "ヤフオク": PlaywrightYahooScraper,
    "ラクマ": PlaywrightRakumaScraper,
}


async def cross_search(
    keyword: str,
    target_profit: float = 20000,
    sales_fee_percent: float = 10.0,
    budget_max: float = 300000,
    min_item_price: float = 5000,
    sources: List[str] = None,
) -> Dict[str, Any]:
    """
    横断検索を実行

    Args:
        keyword: 検索キーワード
        target_profit: 目標利益（円）
        sales_fee_percent: メルカリ売却手数料+送料（%）
        budget_max: 仕入予算上限
        min_item_price: 対象最低価格
        sources: 仕入れ元サイト名リスト（Noneは全部）

    Returns:
        検索・分析結果
    """
    logger.info(f"横断検索開始: {keyword}")

    # 使用する仕入れ元を決定
    if sources is None:
        sources = list(SOURCE_SCRAPERS.keys())

    # ── Step 1: メルカリ相場（売値基準）＋全仕入れ元を並列取得 ──
    mercari = PlaywrightMercariScraper()

    tasks = {"__mercari__": mercari.search(keyword, max_items=40)}
    for name in sources:
        if name in SOURCE_SCRAPERS:
            tasks[name] = SOURCE_SCRAPERS[name]().search(keyword, max_items=40)

    results = await asyncio.gather(*tasks.values(), return_exceptions=True)
    task_results = dict(zip(tasks.keys(), results))

    # ── Step 2: メルカリ相場を計算 ──
    mercari_raw = task_results.get("__mercari__")
    if isinstance(mercari_raw, Exception) or not mercari_raw:
        return {
            "keyword": keyword,
            "error": "メルカリで相場を取得できませんでした",
        }

    mercari_relevant = filter_relevant_products(
        mercari_raw, keyword, min_price=min_item_price
    )
    market = calculate_market_price(mercari_relevant)
    median = market["median_price"]

    if median <= 0:
        return {
            "keyword": keyword,
            "error": "メルカリ相場の計算に必要なデータが不足しています",
            "mercari_sample": len(mercari_relevant),
        }

    net_sale = median * (1 - sales_fee_percent / 100)
    logger.info(f"メルカリ相場中央値: ¥{median:,.0f} / 手取り: ¥{net_sale:,.0f}")

    # ── Step 3: 各仕入れ元の商品を利益計算 ──
    opportunities: List[Dict[str, Any]] = []
    source_summary: Dict[str, int] = {}

    for name in sources:
        src_raw = task_results.get(name)
        if isinstance(src_raw, Exception):
            logger.error(f"{name} エラー: {src_raw}")
            source_summary[name] = 0
            continue
        if not src_raw:
            source_summary[name] = 0
            continue

        # 相場中央値を渡し、本体にしては安すぎる物（アクセサリ/部品）を除外
        src_relevant = filter_relevant_products(
            src_raw, keyword,
            min_price=min_item_price,
            median_hint=median,
        )
        source_summary[name] = len(src_relevant)

        for item in src_relevant:
            purchase_price = item.price
            if purchase_price > budget_max:
                continue

            profit = net_sale - purchase_price
            profit_margin = (profit / median) * 100 if median > 0 else 0
            discount = (
                (median - purchase_price) / median * 100 if median > 0 else 0
            )

            opportunities.append({
                "title": item.title,
                "source_site": item.site_name,
                "purchase_price": round(purchase_price, 0),
                "market_median": round(median, 0),
                "net_sale_price": round(net_sale, 0),
                "profit": round(profit, 0),
                "profit_margin_percent": round(profit_margin, 1),
                "discount_from_median_percent": round(discount, 1),
                "meets_target": profit >= target_profit,
                "buy_url": item.url,
            })

    # 利益でソート
    opportunities.sort(key=lambda x: x["profit"], reverse=True)
    target_met = [o for o in opportunities if o["meets_target"]]

    return {
        "keyword": keyword,
        "market": {
            "median": median,
            "min": market["min_price"],
            "max": market["max_price"],
            "sample_size": market["sample_size"],
            "confidence": market.get("confidence", "medium"),
            "warning": market.get("warning", ""),
        },
        "sales_fee_percent": sales_fee_percent,
        "target_profit": target_profit,
        "net_sale_price": round(net_sale, 0),
        "source_summary": source_summary,
        "total_candidates": len(opportunities),
        "target_met_count": len(target_met),
        "opportunities": opportunities,
        "opportunities_target_met": target_met,
    }
