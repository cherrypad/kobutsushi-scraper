"""
trending() ツール実装

商品の市場トレンド・相場推移を分析
"""

from typing import Dict, List, Any
from datetime import datetime, timedelta
from backend.utils import get_logger

logger = get_logger(__name__)


async def trending(
    product_type: str = "PC",
    days: int = 30,
    metric: str = "avg_price",
) -> Dict[str, Any]:
    """
    市場トレンドを分析

    Args:
        product_type: 商品種別
        days: 分析対象日数
        metric: 分析指標（avg_price, listing_count, sold_count）

    Returns:
        トレンドデータ
    """

    logger.info(f"トレンド分析: {product_type} ({days}日間, {metric})")

    # TODO: DB から過去の価格履歴を取得して分析

    # ダミーデータ（実装例）
    trend_data = []
    base_price = 100000
    today = datetime.utcnow().date()

    for i in range(days, 0, -1):
        date = today - timedelta(days=i)
        # 価格推移をシミュレート
        price_variance = int((days - i) * 500)  # 日々上昇
        price = base_price + price_variance

        trend_data.append({
            "date": date.isoformat(),
            "avg_price": price,
            "listing_count": 100 + (days - i) * 2,
            "sold_count": 30 + (days - i),
            "volatility": round((abs(price_variance) / base_price) * 100, 2),
        })

    # トレンド計算
    if len(trend_data) > 1:
        price_start = trend_data[0]["avg_price"]
        price_end = trend_data[-1]["avg_price"]
        price_change = price_end - price_start
        price_change_percent = (price_change / price_start) * 100 if price_start > 0 else 0

        trend_direction = "上昇" if price_change_percent > 2 else "下降" if price_change_percent < -2 else "横ばい"
    else:
        price_change = 0
        price_change_percent = 0
        trend_direction = "データ不足"

    # 中値
    prices = [d["avg_price"] for d in trend_data]
    median_price = sorted(prices)[len(prices) // 2] if prices else 0

    return {
        "product_type": product_type,
        "analysis_period_days": days,
        "metric": metric,
        "trend_data": trend_data,
        "summary": {
            "start_date": trend_data[0]["date"] if trend_data else None,
            "end_date": trend_data[-1]["date"] if trend_data else None,
            "avg_price_start": trend_data[0]["avg_price"] if trend_data else 0,
            "avg_price_end": trend_data[-1]["avg_price"] if trend_data else 0,
            "price_change": round(price_change, 0),
            "price_change_percent": round(price_change_percent, 2),
            "median_price": median_price,
            "trend_direction": trend_direction,
        },
        "insights": _generate_insights(
            trend_direction,
            price_change_percent,
            trend_data,
        ),
    }


def _generate_insights(
    trend_direction: str,
    price_change_percent: float,
    trend_data: List[Dict[str, Any]],
) -> List[str]:
    """トレンドから洞察を生成"""
    insights = []

    if trend_direction == "上昇":
        if price_change_percent > 10:
            insights.append("⬆️ 相場が大きく上昇中。早期仕入れがおすすめ")
        else:
            insights.append("⬆️ 相場が緩やかに上昇。需要が高まっている傾向")

    elif trend_direction == "下降":
        if price_change_percent < -10:
            insights.append("⬇️ 相場が大きく低下中。在庫リスク注意")
        else:
            insights.append("⬇️ 相場が緩やかに下降。供給過剰の可能性")

    else:
        insights.append("→ 相場は安定。タイミングは影響が小さい")

    # 出品数トレンド
    if len(trend_data) > 1:
        listing_start = trend_data[0].get("listing_count", 0)
        listing_end = trend_data[-1].get("listing_count", 0)

        if listing_end > listing_start * 1.2:
            insights.append("📦 出品数が増加。競争が激化している")
        elif listing_end < listing_start * 0.8:
            insights.append("📦 出品数が減少。商品が不足気味")

    return insights
