#!/usr/bin/env python3
"""
古物商スクレイパー Web UI（実データ版）

メルカリのライブデータから掘り出し物を検出
"""

import streamlit as st
import asyncio
import pandas as pd
from backend.api.cross_search import cross_search, SOURCE_SCRAPERS
from backend.utils import get_logger

logger = get_logger(__name__)

st.set_page_config(
    page_title="相場検索",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── スタイル ──
st.markdown("""
<style>
    [data-testid="stMetricValue"] { font-size: 1.4rem; }
    [data-testid="stMetricLabel"] { font-size: 0.8rem; opacity: 0.7; }
    .block-container { padding-top: 2.5rem; }
</style>
""", unsafe_allow_html=True)

# ── サイドバー（検索条件） ──
with st.sidebar:
    st.subheader("検索条件")

    keyword = st.text_input("キーワード", value="MacBook Air M2")

    target_profit = st.number_input(
        "目標利益（円）", value=20000, step=1000
    )

    sales_fee = st.slider(
        "手数料+送料（%）", min_value=5, max_value=20, value=10, step=1
    )

    budget_max = st.number_input(
        "予算上限（円）", value=300000, step=10000
    )

    min_price = st.number_input(
        "最低価格（円）", value=5000, step=1000,
        help="これ未満の小物を除外"
    )

    sources = st.multiselect(
        "仕入れ元サイト",
        options=list(SOURCE_SCRAPERS.keys()),
        default=list(SOURCE_SCRAPERS.keys()),
        help="メルカリ相場と比較する仕入れ元",
    )

    search_button = st.button(
        "検索", type="primary", use_container_width=True
    )

# ── メイン ──
if not search_button:
    st.caption("左の条件を設定して「検索」を押してください")

if search_button:
    with st.spinner(f"「{keyword}」をメルカリ・{' '.join(sources)}から取得中..."):
        try:
            result = asyncio.run(
                cross_search(
                    keyword=keyword,
                    target_profit=target_profit,
                    sales_fee_percent=sales_fee,
                    budget_max=budget_max,
                    min_item_price=min_price,
                    sources=sources,
                )
            )

            if "error" in result:
                st.error(result["error"])
                st.stop()

            m = result["market"]

            # 相場の信頼度警告
            confidence = m.get("confidence", "medium")
            warning = m.get("warning", "")
            if confidence == "low" and warning:
                st.warning(f"相場の信頼度が低いです: {warning}")

            # 相場サマリー（メルカリ基準）
            conf_label = {"high": "高", "medium": "中", "low": "低", "none": "-"}
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("メルカリ相場", f"¥{int(m['median']):,}")
            c2.metric("最安", f"¥{int(m['min']):,}")
            c3.metric("手取り（手数料後）", f"¥{int(result['net_sale_price']):,}")
            c4.metric(
                "相場サンプル",
                f"{m['sample_size']}",
                f"信頼度: {conf_label.get(confidence, '-')}",
                delta_color="off",
            )

            # 仕入れ元別の取得件数
            summary = result.get("source_summary", {})
            st.caption(
                "仕入れ元取得: "
                + " / ".join(f"{k} {v}件" for k, v in summary.items())
            )

            st.divider()

            # 買い候補
            met = result.get("opportunities_target_met", [])
            st.subheader(
                f"買い候補: {result['target_met_count']} 件"
                f"（全 {result['total_candidates']} 件中）"
            )

            if met:
                for i, d in enumerate(met, 1):
                    with st.container(border=True):
                        st.markdown(f"**[{d['source_site']}]** {d['title']}")
                        c1, c2, c3, c4 = st.columns(4)
                        c1.metric("仕入", f"¥{int(d['purchase_price']):,}")
                        c2.metric("相場", f"¥{int(d['market_median']):,}")
                        c3.metric(
                            "想定利益",
                            f"¥{int(d['profit']):,}",
                            f"-{d['discount_from_median_percent']:.0f}%",
                        )
                        c4.metric("利益率", f"{d['profit_margin_percent']:.0f}%")
                        st.link_button(
                            f"{d['source_site']}で見る",
                            d["buy_url"],
                            use_container_width=True,
                            type="primary" if i == 1 else "secondary",
                        )
            else:
                st.info("目標利益を満たす仕入れ候補はありませんでした")

            # 全候補テーブル
            with st.expander(f"全候補を見る（{result['total_candidates']} 件）"):
                df = pd.DataFrame([
                    {
                        "サイト": o["source_site"],
                        "商品名": o["title"][:45],
                        "仕入": f"¥{int(o['purchase_price']):,}",
                        "想定利益": f"¥{int(o['profit']):,}",
                        "相場比": f"-{o['discount_from_median_percent']:.0f}%",
                        "判定": "買い" if o["meets_target"] else "見送り",
                    }
                    for o in result["opportunities"]
                ])
                st.dataframe(df, use_container_width=True, hide_index=True)

        except Exception as e:
            st.error(f"エラー: {str(e)}")
            logger.error(f"検索エラー: {e}", exc_info=True)
