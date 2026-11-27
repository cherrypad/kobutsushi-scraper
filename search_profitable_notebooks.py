#!/usr/bin/env python3
"""
ノートパソコン検索スクリプト

2万円利益条件でフィルタリングして、買い時の商品を提案
"""

import asyncio
import json
from backend.api.search import search
from backend.api.analyze import analyze
from backend.utils import get_logger

logger = get_logger(__name__)


async def find_profitable_notebooks():
    """利益条件に合うノートパソコンを検索"""

    print("=" * 70)
    print("🔍 ノートパソコン利益検索")
    print("=" * 70)
    print()

    # 条件設定
    TARGET_PROFIT = 20000  # 2万円
    SALES_FEE = 10.0  # 手数料+送料10%
    BUDGET_MAX = 150000  # 予算上限

    print(f"📊 検索条件:")
    print(f"  • 目標利益: ¥{TARGET_PROFIT:,}")
    print(f"  • 販売手数料・送料: {SALES_FEE}%")
    print(f"  • 予算上限: ¥{BUDGET_MAX:,}")
    print()

    # Step 1: 検索実行
    print("🔎 Step 1: 複数サイトでノートパソコンを検索中...")
    print()

    search_result = await search(
        keyword="ノートパソコン",
        product_type="PC",
        budget_range=[0, BUDGET_MAX],
    )

    print(f"✅ 検索完了:")
    print(f"  • 総出品数: {search_result.total_count} 件")
    print(f"  • 内訳:")
    for site, count in search_result.summary.items():
        print(f"    - {site}: {count} 件")
    print()

    if search_result.total_count == 0:
        print("❌ 該当商品がありません")
        return

    # Step 2: 利益分析
    print("💰 Step 2: 利益分析中...")
    print()

    analysis_result = await analyze(
        products=search_result.items,
        sales_fee_percent=SALES_FEE,
        target_profit=TARGET_PROFIT,
    )

    print(f"📈 分析結果:")
    print(f"  • 分析対象: {analysis_result['analyzed_count']} 件")
    print(f"  • 目標達成: {analysis_result['target_met_count']} 件 ✨")
    print(f"  • 平均利益率: {analysis_result['avg_profit_margin']:.1f}%")
    print()

    # Step 3: 利益条件を満たす商品を表示
    profitable = analysis_result.get("results_target_met", [])

    if not profitable:
        print("❌ 条件を満たす商品がありません")
        print()
        print("💡 参考：全商品の利益分析結果:")
        all_results = analysis_result.get("results", [])
        for item in all_results[:5]:  # 上位5件表示
            print(
                f"  • {item['title'][:40]:40s} | "
                f"仕入¥{item['purchase_price']:>7,} | "
                f"利益¥{item['profit']:>7,} | "
                f"({item['profit_margin_percent']:>5.1f}%)"
            )
        return

    print("=" * 70)
    print("🎉 条件を満たす買い時ノートパソコン")
    print("=" * 70)
    print()

    for i, item in enumerate(profitable, 1):
        print(f"{i}. {item['title']}")
        print(f"   サイト: {item['site']:15s} | 状態: {item['condition']}")
        print(
            f"   仕入価格: ¥{item['purchase_price']:>7,} "
            f"→ 相場: ¥{item['market_price']:>7,} "
            f"(手数料後: ¥{item['net_sale_price']:>7,})"
        )
        print(f"   📊 利益: ¥{item['profit']:>7,} ({item['profit_margin_percent']:>5.1f}%) ✅")

        # 購入リンク
        if "mercari" in item["product_id"].lower():
            print(f"   🛒 メルカリで検索: https://jp.mercari.com/search?keyword={item['title']}")

        print()

    # Step 4: 購入判定
    print("=" * 70)
    print("💡 推奨アクション")
    print("=" * 70)
    print()

    total_potential_profit = sum(item["profit"] for item in profitable)
    print(f"🎯 見つかった買い時商品: {len(profitable)} 件")
    print(f"💰 合計利益ポテンシャル: ¥{total_potential_profit:,}")
    print()

    if profitable:
        top_item = profitable[0]
        print(f"⭐ 最優先推奨: {top_item['title']}")
        print(f"   仕入: ¥{top_item['purchase_price']:,} "
              f"→ 利益: ¥{top_item['profit']:,}")
        print(f"   サイト: {top_item['site']}")
        print()


async def main():
    """メイン実行"""
    try:
        await find_profitable_notebooks()
    except Exception as e:
        logger.error(f"エラーが発生しました: {e}")
        print(f"❌ エラー: {e}")


if __name__ == "__main__":
    asyncio.run(main())
