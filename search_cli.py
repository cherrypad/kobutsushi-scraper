#!/usr/bin/env python3
"""
せどり横断検索 CLI

メルカリ相場を基準に、ヤフオク・ラクマから利益が出る仕入れ候補を検出。
候補は必ず商品ページURLを併記する。

使い方:
    python search_cli.py "ThinkPad X1 Carbon Gen11"
    python search_cli.py "MacBook Air M2 256GB" --profit 10000 --budget 100000
"""

import sys
import asyncio
import argparse
from backend.api.cross_search import cross_search, SOURCE_SCRAPERS


async def run(args):
    result = await cross_search(
        keyword=args.keyword,
        target_profit=args.profit,
        sales_fee_percent=args.fee,
        budget_max=args.budget,
        min_item_price=args.min_price,
        sources=args.sources,
    )

    if "error" in result:
        print(f"❌ {result['error']}")
        return

    m = result["market"]
    conf = {"high": "高", "medium": "中", "low": "低", "none": "-"}

    print("=" * 72)
    print(f"検索: {result['keyword']}")
    print("=" * 72)
    print(
        f"メルカリ相場: ¥{int(m['median']):,} "
        f"(信頼度{conf.get(m['confidence'], '-')} / サンプル{m['sample_size']}件)"
    )
    if m.get("warning"):
        print(f"  ⚠️ {m['warning']}")
    print(f"手取り(手数料{result['sales_fee_percent']:.0f}%後): ¥{int(result['net_sale_price']):,}")
    print(f"仕入れ元取得: " + " / ".join(
        f"{k} {v}件" for k, v in result["source_summary"].items()
    ))
    print()

    met = result["opportunities_target_met"]
    print(
        f"買い候補: {result['target_met_count']}件 "
        f"(利益¥{int(result['target_profit']):,}以上 / 全{result['total_candidates']}候補)"
    )
    print("-" * 72)

    if not met:
        print("条件を満たす候補はありませんでした")
        return

    for i, o in enumerate(met, 1):
        print(
            f"{i:2d}. [{o['source_site']}] 利益¥{int(o['profit']):,} "
            f"(仕入¥{int(o['purchase_price']):,} / 相場-{o['discount_from_median_percent']:.0f}%)"
        )
        print(f"    {o['title']}")
        print(f"    🔗 {o['buy_url']}")
        print()


def main():
    parser = argparse.ArgumentParser(description="せどり横断検索")
    parser.add_argument("keyword", help="検索キーワード（機種名・型番）")
    parser.add_argument("--profit", type=float, default=5000, help="目標利益（円）")
    parser.add_argument("--fee", type=float, default=10.0, help="手数料+送料（%）")
    parser.add_argument("--budget", type=float, default=300000, help="予算上限（円）")
    parser.add_argument("--min-price", type=float, default=5000, help="対象最低価格（円）")
    parser.add_argument(
        "--sources", nargs="+", default=list(SOURCE_SCRAPERS.keys()),
        help=f"仕入れ元サイト（選択肢: {', '.join(SOURCE_SCRAPERS.keys())}）"
    )
    args = parser.parse_args()
    asyncio.run(run(args))


if __name__ == "__main__":
    main()
