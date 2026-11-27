#!/usr/bin/env python3
"""
古物商スクレイパー Web UI

Streamlit で実装した即座に使える Web アプリ
"""

import streamlit as st
import asyncio
import pandas as pd
from backend.api.search import search
from backend.api.analyze import analyze
from backend.utils import get_logger

logger = get_logger(__name__)

# ページ設定
st.set_page_config(
    page_title="古物商スクレイパー",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("💰 古物商スクレイパー - 利益検索ツール")
st.markdown("""
**仕入元**（じゃんぱら・高く売れるコムなど）から安く仕入れて、
**メルカリ相場**で売却。利益が出る商品を自動検出
""")
st.info("💡 メルカリは相場確認用。実際の仕入はじゃんぱらなど買取業者から")

# サイドバー設定
st.sidebar.header("🔧 検索条件設定")

keyword = st.sidebar.text_input(
    "🔍 検索キーワード",
    value="ノートパソコン",
    help="例: MacBook Pro, Dell XPS, ThinkPad等"
)

target_profit = st.sidebar.number_input(
    "💵 目標利益（円）",
    value=20000,
    step=1000,
    help="1台あたりの最小利益目安"
)

sales_fee = st.sidebar.slider(
    "📊 販売手数料+送料（%）",
    min_value=5,
    max_value=20,
    value=10,
    step=1,
    help="メルカリ手数料10%+送料等を考慮"
)

budget_max = st.sidebar.number_input(
    "💳 予算上限（円）",
    value=150000,
    step=10000,
    help="仕入価格の上限"
)

# メイン画面
col1, col2 = st.columns([3, 1])

with col1:
    st.subheader("📋 検索設定")
    st.info(
        f"""
        • 検索: **{keyword}**
        • 目標利益: **¥{target_profit:,}**
        • 手数料率: **{sales_fee}%**
        • 予算: **¥{budget_max:,}** まで
        """
    )

with col2:
    search_button = st.button("🔍 検索開始", key="search_btn", use_container_width=True)

# 検索実行
if search_button:
    with st.spinner("🔎 複数サイトを検索中..."):
        try:
            # 検索実行
            search_result = asyncio.run(
                search(
                    keyword=keyword,
                    product_type="PC",
                    budget_range=[0, budget_max],
                )
            )

            if search_result.total_count == 0:
                st.error("❌ 該当商品が見つかりません")
            else:
                # 検索結果表示
                st.success(
                    f"✅ {search_result.total_count} 件の商品を検出"
                )

                # サイト別内訳
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("総出品数", search_result.total_count)
                with col2:
                    sites_summary = " / ".join(
                        [f"{site}: {count}件"
                         for site, count in search_result.summary.items()]
                    )
                    st.caption(f"🏪 {sites_summary}")

                st.divider()

                # 利益分析実行
                with st.spinner("💰 利益分析中..."):
                    analysis_result = asyncio.run(
                        analyze(
                            products=search_result.items,
                            sales_fee_percent=sales_fee,
                            target_profit=target_profit,
                        )
                    )

                # 分析結果サマリー
                st.subheader("📊 分析結果")

                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric(
                        "分析対象",
                        analysis_result["analyzed_count"],
                        "件"
                    )
                with col2:
                    st.metric(
                        "条件達成",
                        analysis_result["target_met_count"],
                        "件",
                        delta="✨利益確定",
                        delta_color="off"
                    )
                with col3:
                    st.metric(
                        "平均利益率",
                        f"{analysis_result['avg_profit_margin']:.1f}%",
                    )
                with col4:
                    st.metric(
                        "合計利益",
                        f"¥{int(analysis_result['total_profit']):,}",
                    )

                st.divider()

                # 利益条件を満たす商品
                profitable = analysis_result.get("results_target_met", [])

                if profitable:
                    st.subheader(f"🎉 条件を満たす買い時商品 ({len(profitable)}件)")

                    for i, item in enumerate(profitable, 1):
                        with st.container(border=True):
                            # 商品情報ヘッダー
                            col1, col2, col3 = st.columns([2, 1, 1])
                            with col1:
                                st.write(f"**{i}. {item['title']}**")
                            with col2:
                                st.caption(f"状態: {item['condition']}")
                            with col3:
                                st.caption(f"出典: {item['site']}")

                            # 価格・利益情報
                            col1, col2, col3, col4 = st.columns(4)
                            with col1:
                                st.metric("仕入", f"¥{int(item['purchase_price']):,}")
                            with col2:
                                st.metric("相場", f"¥{int(item['market_price']):,}")
                            with col3:
                                st.metric("手数料後", f"¥{int(item['net_sale_price']):,}")
                            with col4:
                                # 利益をハイライト
                                col_profit, col_rate = st.columns(2)
                                with col_profit:
                                    st.metric(
                                        "利益",
                                        f"¥{int(item['profit']):,}",
                                        delta=f"{item['profit_margin_percent']:.1f}%",
                                        delta_color="off"
                                    )

                            # 仕入元購入ボタン
                            col1, col2 = st.columns(2)
                            with col1:
                                # じゃんぱらで仕入
                                janpara_url = f"https://www.janpara.co.jp/search?keyword={item['title'].replace(' ', '+')}"
                                st.link_button(
                                    "🏪 じゃんぱらで仕入",
                                    janpara_url,
                                    use_container_width=True,
                                    type="primary" if i == 1 else "secondary"
                                )
                            with col2:
                                # メルカリで相場確認
                                mercari_url = f"https://jp.mercari.com/search?keyword={item['title'].replace(' ', '+')}"
                                st.link_button(
                                    "📊 メルカリ相場確認",
                                    mercari_url,
                                    use_container_width=True
                                )

                else:
                    st.warning(
                        f"⚠️ 目標利益 ¥{target_profit:,} を満たす商品が見つかりません"
                    )

                st.divider()

                # 全商品の利益分析結果表示
                with st.expander("📈 全商品の分析結果を表示"):
                    all_results = analysis_result.get("results", [])
                    df = pd.DataFrame([
                        {
                            "順位": i,
                            "商品名": r["title"][:40],
                            "サイト": r["site"],
                            "仕入価格": f"¥{int(r['purchase_price']):,}",
                            "相場": f"¥{int(r['market_price']):,}",
                            "利益": f"¥{int(r['profit']):,}",
                            "利益率": f"{r['profit_margin_percent']:.1f}%",
                            "状態": r["condition"],
                        }
                        for i, r in enumerate(all_results, 1)
                    ])
                    st.dataframe(df, use_container_width=True, hide_index=True)

        except Exception as e:
            st.error(f"❌ エラーが発生しました: {str(e)}")
            logger.error(f"検索エラー: {e}")

# フッター
st.divider()
st.markdown("""
---
**💡 使い方**
1. サイドバーで検索条件を設定（キーワード、目標利益、予算）
2. 「🔍 検索開始」をクリック
3. 利益が出る商品が一覧表示される
4. **「🏪 じゃんぱらで仕入」** → 仕入元で購入
5. **「📊 メルカリ相場確認」** → 相場確認・出品者リサーチ

**ビジネスフロー**
```
じゃんぱら（仕入） → 商品確保 → メルカリ（出品） → 売却 → 利益獲得
```

**⚠️ 注意事項**
- 表示される相場はモック実装版です（実スクレイピング版も別途実装済み）
- 実際の取引には市場確認が必要です
- メルカリは相場確認用。仕入は買取業者から
- 自己責任でご利用ください
""")
