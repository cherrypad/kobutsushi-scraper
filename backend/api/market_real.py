"""
実データベースの相場計算

メルカリ出品価格の中央値を相場として使用
"""

import statistics
from typing import List, Dict, Any
from backend.scrapers.base import Product
from backend.utils import get_logger

logger = get_logger(__name__)


def calculate_market_price(products: List[Product]) -> Dict[str, Any]:
    """
    商品リストから相場を計算（中央値ベース）

    Args:
        products: スクレイピングした商品リスト

    Returns:
        相場統計
    """
    if not products:
        return {
            "avg_price": 0,
            "median_price": 0,
            "min_price": 0,
            "max_price": 0,
            "sample_size": 0,
        }

    # 異常値除去：1円スタートなど極端に安い出品を除外
    prices = [p.price for p in products if p.price > 0]

    if not prices:
        return {
            "avg_price": 0,
            "median_price": 0,
            "min_price": 0,
            "max_price": 0,
            "sample_size": 0,
        }

    # 中央値を基準に、極端な外れ値を除外
    median = statistics.median(prices)

    # 中央値の20%〜300%の範囲内の価格のみ採用（1円スタート等を除外）
    filtered = [p for p in prices if median * 0.2 <= p <= median * 3.0]

    if not filtered:
        filtered = prices

    return {
        "avg_price": round(statistics.mean(filtered), 0),
        "median_price": round(statistics.median(filtered), 0),
        "min_price": round(min(filtered), 0),
        "max_price": round(max(filtered), 0),
        "sample_size": len(filtered),
        "raw_sample_size": len(prices),
    }


# アクセサリ・周辺機器を示すキーワード（本体ではない）
ACCESSORY_KEYWORDS = [
    "ケース", "カバー", "フィルム", "フィルター", "保護", "覗き見",
    "バッテリー", "充電", "ケーブル", "アダプタ", "アダプター", "電源",
    "スタンド", "キーボードカバー", "スキンシール", "シール", "ステッカー",
    "互換", "交換用", "部品", "パーツ", "ロジックボード", "マザーボード",
    "液晶", "パネル", "トップケース", "ヒンジ", "ファン", "スピーカー",
    "ジャンク", "部品取り", "の為", "対応", "用ケース", "収納",
    "スリーブ", "ポーチ", "バッグ", "ハブ", "変換", "ドック",
]


def filter_relevant_products(
    products: List[Product],
    keyword: str,
    min_price: float = 5000,
    median_hint: float = 0,
    min_ratio_to_median: float = 0.35,
) -> List[Product]:
    """
    キーワードに関連する「本体」商品のみをフィルタ

    Args:
        products: 商品リスト
        keyword: 検索キーワード
        min_price: 最低価格（絶対値）
        median_hint: 相場中央値（分かっていれば）。これの一定割合未満を除外
        min_ratio_to_median: 中央値に対する最低価格比（本体判定）

    Returns:
        フィルタ済み商品リスト
    """
    keywords = keyword.lower().split()

    # 相場が分かっている場合、本体としての最低ラインを設定
    price_floor = min_price
    if median_hint > 0:
        price_floor = max(min_price, median_hint * min_ratio_to_median)

    relevant = []
    for p in products:
        title_lower = p.title.lower()

        # 最低価格フィルタ
        if p.price < price_floor:
            continue

        # 先頭キーワード必須
        if keywords and keywords[0] not in title_lower:
            continue

        # アクセサリ・部品を除外
        if any(acc in p.title for acc in ACCESSORY_KEYWORDS):
            continue

        relevant.append(p)

    return relevant
