"""
recommend() ツール実装

条件に合わせて販売対象物を推奨
"""

from typing import Dict, List, Any, Optional
from backend.api.market import get_market_price
from backend.api.analyze import analyze
from backend.utils import get_logger

logger = get_logger(__name__)


async def recommend(
    keyword: Optional[str] = None,
    profit_min: float = 10,
    price_discount_min: float = 20,
    product_type: str = "PC",
    condition: Optional[str] = None,
    limit: int = 5,
    products: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """
    条件に合う販売対象物を推奨

    Args:
        keyword: 商品キーワード（search() の結果から）
        profit_min: 最小利益率（%）
        price_discount_min: 最小割引率（%）
        product_type: 商品種別
        condition: コンディション（新品, 美品, 良品）
        limit: 提案件数
        products: search() 結果のリスト

    Returns:
        推奨商品リスト
    """

    if not products:
        products = []

    logger.info(
        f"推奨分析開始: 利益率 {profit_min}%, 割引 {price_discount_min}%"
    )

    # 分析実行
    analysis_result = await analyze(products)

    recommendations = []

    for result in analysis_result.get("results", []):
        try:
            # 条件チェック
            if result.get("profit_margin_percent", 0) < profit_min:
                continue

            # 割引率チェック
            market_price = result.get("market_price", 0)
            purchase_price = result.get("purchase_price", 0)
            discount_rate = (
                (market_price - purchase_price) / market_price * 100
                if market_price > 0
                else 0
            )

            if discount_rate < price_discount_min:
                continue

            # コンディションチェック
            if condition:
                product_condition = (
                    products[
                        next(
                            i
                            for i, p in enumerate(products)
                            if p.get("id") == result.get("product_id")
                        )
                    ]
                    .get("condition", "")
                )
                if product_condition != condition:
                    continue

            recommendation = {
                "product_id": result.get("product_id"),
                "title": result.get("title"),
                "purchase_price": result.get("purchase_price"),
                "market_price": result.get("market_price"),
                "profit": result.get("profit"),
                "profit_margin_percent": result.get("profit_margin_percent"),
                "roi_percent": result.get("roi_percent"),
                "discount_rate_percent": round(discount_rate, 2),
                "feasibility_score": result.get("feasibility_score"),
                "risk_level": result.get("risk_level"),
                "recommendation_reason": _get_reason(
                    result.get("profit_margin_percent", 0),
                    discount_rate,
                    result.get("feasibility_score", 0),
                ),
            }
            recommendations.append(recommendation)

        except (KeyError, ValueError, StopIteration):
            continue

    # 利益でソート
    recommendations.sort(key=lambda x: x.get("profit", 0), reverse=True)

    # 件数制限
    recommendations = recommendations[:limit]

    return {
        "recommendation_count": len(recommendations),
        "total_eligible": len([r for r in analysis_result.get("results", [])
                               if r.get("profit_margin_percent", 0) >= profit_min]),
        "criteria": {
            "profit_min_percent": profit_min,
            "price_discount_min_percent": price_discount_min,
            "product_type": product_type,
            "condition": condition,
        },
        "recommendations": recommendations,
    }


def _get_reason(profit_margin: float, discount_rate: float, feasibility: float) -> str:
    """推奨理由を生成"""
    reasons = []

    if profit_margin > 30:
        reasons.append("利益率が高い")
    elif profit_margin > 15:
        reasons.append("十分な利益が見込める")

    if discount_rate > 40:
        reasons.append("割安")
    elif discount_rate > 20:
        reasons.append("適切な価格")

    if feasibility > 80:
        reasons.append("リスク低い")
    elif feasibility > 50:
        reasons.append("リスク中程度")

    return " / ".join(reasons) if reasons else "条件を満たしている"
