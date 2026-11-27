"""
ラクマ Playwright スクレイパー

ヘッドレスブラウザでラクマ（fril.jp）の出品を取得
"""

import re
from typing import List, Optional
from .base import ProductScraper, Product
from backend.utils import get_logger

logger = get_logger(__name__)


class PlaywrightRakumaScraper(ProductScraper):
    """ラクマ Playwright スクレイパー（実データ取得）"""

    site_name = "ラクマ"
    base_url = "https://fril.jp/s"

    async def search(self, keyword: str, max_items: int = 40) -> List[Product]:
        """ラクマで実検索（ヘッドレスブラウザ使用）"""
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

                query = keyword.replace(" ", "+")
                url = f"{self.base_url}?query={query}"
                logger.info(f"ラクマ検索開始: {keyword}")

                await page.goto(
                    url, wait_until="domcontentloaded", timeout=30000
                )
                await page.wait_for_timeout(3000)

                items = await page.query_selector_all("div.item")
                logger.info(f"ラクマ: {len(items)} 件の要素を検出")

                for item in items[:max_items]:
                    try:
                        text = await item.inner_text()

                        # SOLD OUT は除外（購入できない）
                        if "SOLD OUT" in text:
                            continue

                        link = await item.query_selector(
                            'a[href*="item.fril"]'
                        )
                        if not link:
                            continue
                        href = await link.get_attribute("href")

                        # 商品ID
                        product_id = href.split("/")[-1] if href else ""

                        # 商品名（imgのaltまたはテキスト先頭行）
                        img = await item.query_selector("img")
                        title = await img.get_attribute("alt") if img else ""
                        if not title:
                            # テキストの最初の非空行をタイトルに
                            lines = [
                                ln.strip()
                                for ln in text.split("\n")
                                if ln.strip() and "¥" not in ln
                            ]
                            title = lines[0] if lines else ""

                        # 価格
                        price = self._extract_price(text)

                        if not title or price <= 0:
                            continue

                        product = Product(
                            id=f"rakuma_{product_id}",
                            title=title.strip(),
                            price=price,
                            site_name=self.site_name,
                            url=href or "",
                            condition="ラクマ出品中",
                        )
                        products.append(product)

                    except Exception as e:
                        logger.debug(f"ラクマ: 商品パース失敗 - {e}")
                        continue

                await browser.close()

            logger.info(f"ラクマ: {keyword} で {len(products)} 件取得")
            return products

        except Exception as e:
            logger.error(f"ラクマ Playwright エラー: {e}")
            return []

    @staticmethod
    def _extract_price(text: str) -> float:
        """テキストから価格を抽出（例: '¥85,000'）"""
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
