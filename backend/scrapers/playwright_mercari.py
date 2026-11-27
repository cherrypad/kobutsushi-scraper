"""
メルカリ Playwright スクレイパー

ヘッドレスブラウザで実際のメルカリ検索結果を取得
"""

import asyncio
from typing import List, Optional
from .base import ProductScraper, Product
from backend.utils import get_logger

logger = get_logger(__name__)


class PlaywrightMercariScraper(ProductScraper):
    """メルカリ Playwright スクレイパー（実データ取得）"""

    site_name = "メルカリ"
    base_url = "https://jp.mercari.com/search"

    async def search(self, keyword: str, max_items: int = 30) -> List[Product]:
        """
        メルカリで実検索（ヘッドレスブラウザ使用）

        Args:
            keyword: 検索キーワード
            max_items: 最大取得件数

        Returns:
            商品リスト
        """
        from playwright.async_api import async_playwright

        products: List[Product] = []

        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                context = await browser.new_context(
                    user_agent=(
                        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) "
                        "Chrome/120.0.0.0 Safari/537.36"
                    ),
                    locale="ja-JP",
                )
                page = await context.new_page()

                # 検索ページへ（売り切れ除外=on_sale, 安い順）
                url = (
                    f"{self.base_url}?keyword={keyword}"
                    f"&status=on_sale&sort=price&order=asc"
                )
                logger.info(f"メルカリ検索開始: {keyword}")

                await page.goto(url, wait_until="networkidle", timeout=30000)
                await page.wait_for_timeout(2000)

                # 商品リンクが表示されるまで待機
                try:
                    await page.wait_for_selector(
                        'a[href*="/item/"]',
                        timeout=15000,
                    )
                except Exception:
                    logger.warning("メルカリ: 商品要素が見つかりません")
                    await browser.close()
                    return []

                # 商品リンクを取得
                items = await page.query_selector_all('a[href*="/item/"]')
                logger.info(f"メルカリ: {len(items)} 件の要素を検出")

                for item in items[:max_items]:
                    try:
                        href = await item.get_attribute("href")
                        if not href:
                            continue

                        # 商品ID（クエリパラメータ除去）
                        product_id = href.split("?")[0].split("/")[-1]

                        # 商品名（img alt から）
                        img = await item.query_selector("img")
                        title = await img.get_attribute("alt") if img else ""
                        # 「のサムネイル」を除去
                        title = title.replace("のサムネイル", "").strip()

                        # 価格（innerText から抽出: "¥\n49,000\n\n商品名"）
                        text = await item.inner_text()
                        price = self._extract_price(text)

                        if not title or price <= 0:
                            continue

                        full_url = (
                            f"https://jp.mercari.com{href.split('?')[0]}"
                            if href.startswith("/")
                            else href
                        )

                        product = Product(
                            id=f"mercari_{product_id}",
                            title=title,
                            price=price,
                            site_name=self.site_name,
                            url=full_url,
                            condition="メルカリ出品中",
                        )
                        products.append(product)

                    except Exception as e:
                        logger.debug(f"メルカリ: 商品パース失敗 - {e}")
                        continue

                await browser.close()

            logger.info(f"メルカリ: {keyword} で {len(products)} 件取得")
            return products

        except Exception as e:
            logger.error(f"メルカリ Playwright エラー: {e}")
            return []

    @staticmethod
    def _extract_price(text: str) -> float:
        """innerText から価格を抽出（例: '¥\\n49,000\\n\\n商品名' → 49000）"""
        import re

        # ¥ の後の数字を取得
        match = re.search(r"[¥￥]\s*([0-9,]+)", text)
        if match:
            try:
                return float(match.group(1).replace(",", ""))
            except ValueError:
                return 0
        return 0

    async def get_product_details(self, url: str) -> Optional[Product]:
        """商品詳細取得（未実装）"""
        return None
