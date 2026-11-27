"""
analyze() ツール実装

複数商品の利益率・リスクを一括分析
"""

from typing import Dict, List, Any
from backend.api.market import get_market_price
from backend.utils import get_logger

logger = get_logger(__name__)


async def analyze(
    products: List[Dict[str, Any]],
    include_metrics: List[str] = None,
    sales_fee_percent: float = 10.0,
    target_profit: float = 0,
) -> Dict[str, Any]:
    """
    複数商品の利益分析

    Args:
        products: 商品リスト
            [
              {"title": "...", "price": 50000, "site": "メルカリ", "condition": "美品"},
              ...
            ]
        include_metrics: 含める指標
        sales_fee_percent: 販売手数料+送料等（%）
        target_profit: 目標利益（円）

    Returns:
        分析結果
    """

    if include_metrics is None:
        include_metrics = ["profit_margin", "roi", "feasibility"]

    analysis_results = []

    for product in products:
        try:
            # 市場相場を取得
            market_data = await get_market_price(
                product_name=product.get("title", ""),
                product_type="PC",
            )

            purchase_price = float(product.get("price", 0))
            market_price = float(market_data.get("avg_price", 0))

            # 手数料を考慮した実売上を計算
            # 実売上 = 相場価格 × (1 - 手数料%)
            net_sale_price = market_price * (1 - sales_fee_percent / 100)

            # 利益計算（手数料差し引き後）
            profit = net_sale_price - purchase_price
            profit_margin = (profit / market_price) * 100 if market_price > 0 else 0

            # リスク判定
            risk_score = _calculate_risk(product, market_data)
            feasibility = 100 - risk_score

            result = {
                "product_id": product.get("id", ""),
                "title": product.get("title", ""),
                "site": product.get("site", ""),
                "condition": product.get("condition", ""),
                "purchase_price": round(purchase_price, 0),
                "market_price": round(market_price, 0),
                "net_sale_price": round(net_sale_price, 0),
                "profit": round(profit, 0),
                "meets_target": profit >= target_profit,
            }

            if "profit_margin" in include_metrics:
                result["profit_margin_percent"] = round(profit_margin, 2)

            if "roi" in include_metrics:
                roi = (profit / purchase_price) * 100 if purchase_price > 0 else 0
                result["roi_percent"] = round(roi, 2)

            if "feasibility" in include_metrics:
                result["feasibility_score"] = round(feasibility, 1)
                result["risk_level"] = _risk_level(risk_score)

            analysis_results.append(result)

        except Exception as e:
            logger.error(f"分析エラー: {product.get('title')} - {e}")
            continue

    # 利益でソート（高い順）
    analysis_results.sort(key=lambda x: x.get("profit", 0), reverse=True)

    # 目標利益を達成しているものだけをフィルタ
    target_met = [r for r in analysis_results if r.get("meets_target", False)]

    return {
        "analyzed_count": len(analysis_results),
        "target_profit": target_profit,
        "sales_fee_percent": sales_fee_percent,
        "total_profit": sum(r.get("profit", 0) for r in analysis_results),
        "avg_profit_margin": (
            sum(r.get("profit_margin_percent", 0) for r in analysis_results)
            / len(analysis_results)
            if analysis_results
            else 0
        ),
        "target_met_count": len(target_met),
        "results": analysis_results,
        "results_target_met": target_met,
    }


def _calculate_risk(product: Dict[str, Any], market_data: Dict[str, Any]) -> float:
    """
    商品のリスクスコアを計算（0-100、高いほどリスク大）

    Args:
        product: 商品情報
        market_data: 市場データ

    Returns:
        リスクスコア
    """
    risk = 0.0

    # 条件による加点
    condition = product.get("condition", "")
    if condition == "新品":
        risk += 0
    elif condition == "美品":
        risk += 10
    elif condition == "良品":
        risk += 25
    else:
        risk += 40

    # 価格乖離による加点
    purchase_price = float(product.get("price", 0))
    market_price = float(market_data.get("avg_price", 100000))

    discount_rate = ((market_price - purchase_price) / market_price) * 100
    if discount_rate < 10:
        risk += 50  # 相場に近い = 売却時の価格低下リスク
    elif discount_rate > 50:
        risk += 30  # 安すぎる = 商品に問題がある可能性

    return min(risk, 100)


def _risk_level(risk_score: float) -> str:
    """リスクスコアをレベルに変換"""
    if risk_score < 20:
        return "低"
    elif risk_score < 50:
        return "中"
    else:
        return "高"
