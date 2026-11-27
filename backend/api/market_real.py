"""
実データベースの相場計算

メルカリ出品価格の中央値を相場として使用
"""

import statistics
from typing import List, Dict, Any
from backend.scrapers.base import Product
from backend.utils import get_logger

logger = get_logger(__name__)


def _empty_market() -> Dict[str, Any]:
    return {
        "avg_price": 0,
        "median_price": 0,
        "min_price": 0,
        "max_price": 0,
        "sample_size": 0,
        "raw_sample_size": 0,
        "confidence": "none",
        "warning": "相場データが取得できませんでした",
    }


def calculate_market_price(products: List[Product]) -> Dict[str, Any]:
    """
    商品リストから相場を計算（IQRベースの頑健な外れ値除去）

    Args:
        products: スクレイピングした商品リスト

    Returns:
        相場統計（confidence: high/medium/low、warning付き）
    """
    if not products:
        return _empty_market()

    prices = sorted(p.price for p in products if p.price > 0)
    if not prices:
        return _empty_market()

    # IQR（四分位範囲）で外れ値を除去
    # 安いアクセサリや1円スタートが混ざっても頑健に中心を捉える
    if len(prices) >= 4:
        q1 = statistics.quantiles(prices, n=4)[0]
        q3 = statistics.quantiles(prices, n=4)[2]
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        filtered = [p for p in prices if lower <= p <= upper]
    else:
        filtered = prices

    if not filtered:
        filtered = prices

    median = statistics.median(filtered)

    # 信頼度判定
    # サンプル数と、価格のばらつき（変動係数）で評価
    n = len(filtered)
    mean = statistics.mean(filtered)
    cv = (statistics.pstdev(filtered) / mean) if mean > 0 else 1.0

    warning = ""
    if n < 3:
        confidence = "low"
        warning = (
            "相場サンプルが少なすぎます。"
            "より具体的なキーワード（機種名・型番）で検索してください"
        )
    elif cv > 0.6:
        confidence = "low"
        warning = (
            "価格のばらつきが大きく相場が不安定です。"
            "キーワードを具体的にすると精度が上がります"
        )
    elif n < 6:
        confidence = "medium"
    else:
        confidence = "high"

    return {
        "avg_price": round(mean, 0),
        "median_price": round(median, 0),
        "min_price": round(min(filtered), 0),
        "max_price": round(max(filtered), 0),
        "sample_size": n,
        "raw_sample_size": len(prices),
        "confidence": confidence,
        "warning": warning,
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


def _normalize(text: str) -> str:
    """
    表記ゆれを吸収する正規化

    - 小文字化・全角→半角（NFKC）
    - スペース/中黒/ハイフンを除去
    - 「第11世代」「11世代」→「gen11」に寄せる
    - 「gen 11」「g11」→「gen11」に寄せる
    """
    import re
    import unicodedata

    t = unicodedata.normalize("NFKC", text).lower()

    # 「第N世代」「N世代」→「N世代」に正規化（CPU世代。モデル世代genとは別物）
    t = re.sub(r"第(\d+)\s*世代", r"\1世代", t)
    # 「gen 11」「gen-11」→「gen11」（X1 Carbon等のモデル世代）
    t = re.sub(r"gen[\s\-]*(\d+)", r"gen\1", t)

    # 区切り文字を除去
    t = re.sub(r"[\s\-_/・,，.。（）()\[\]【】]", "", t)
    return t


# 一致必須から除外する一般語（これ単体では機種を特定しない）
_STOPWORDS = {"the", "pc", "ノートpc", "ノート", "本体", "美品", "良品", "中古"}


def filter_relevant_products(
    products: List[Product],
    keyword: str,
    min_price: float = 5000,
    median_hint: float = 0,
    min_ratio_to_median: float = 0.35,
    strict_match: bool = True,
) -> List[Product]:
    """
    キーワードに関連する「本体」商品のみをフィルタ

    Args:
        products: 商品リスト
        keyword: 検索キーワード
        min_price: 最低価格（絶対値）
        median_hint: 相場中央値（分かっていれば）。これの一定割合未満を除外
        min_ratio_to_median: 中央値に対する最低価格比（本体判定）
        strict_match: True なら全キーワードの一致を必須にする（世代ズレ対策）

    Returns:
        フィルタ済み商品リスト
    """
    # キーワードを正規化トークンに分解（世代表記も正規化）
    raw_tokens = [t for t in keyword.lower().split() if t not in _STOPWORDS]
    norm_tokens = [_normalize(t) for t in raw_tokens]
    norm_tokens = [t for t in norm_tokens if t]

    # 相場が分かっている場合、本体としての最低ラインを設定
    price_floor = min_price
    if median_hint > 0:
        price_floor = max(min_price, median_hint * min_ratio_to_median)

    relevant = []
    for p in products:
        # 最低価格フィルタ
        if p.price < price_floor:
            continue

        # アクセサリ・部品を除外
        if any(acc in p.title for acc in ACCESSORY_KEYWORDS):
            continue

        title_norm = _normalize(p.title)

        if strict_match:
            # 全キーワードが（正規化後に）タイトルに含まれること
            if not all(tok in title_norm for tok in norm_tokens):
                continue
        else:
            # 先頭キーワードのみ必須（旧挙動）
            if norm_tokens and norm_tokens[0] not in title_norm:
                continue

        relevant.append(p)

    return relevant
