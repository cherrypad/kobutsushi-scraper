"""
ヤフオク Playwright スクレイパー

ヘッドレスブラウザでヤフオクの出品中・落札相場を取得
"""

import asyncio
from typing import List, Optional
from .base import ProductScraper, Product
from backend.utils import get_logger

logger = get_logger(__name__)


class PlaywrightYahooScraper(ProductScraper):
    """ヤフオク Playwright スクレイパー（実データ取得）"""

    site_name = "ヤフオク"
    base_url = "https://auctions.yahoo.co.jp/search/search"

    async def search(self, keyword: str, max_items: int = 30) -> List[Product]:
        """
        ヤフオクで実検索（ヘッドレスブラウザ使用）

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

                # 検索URL（価格安い順）
                url = f"{self.base_url}?p={keyword}&n=50&s1=cbids&o1=a"
                logger.info(f"ヤフオク検索開始: {keyword}")

                await page.goto(url, wait_until="networkidle", timeout=30000)
                await page.wait_for_timeout(2000)

                # auction リンクが表示されるまで待機
                try:
                    await page.wait_for_selector(
                        'a[href*="/auction/"]',
                        timeout=15000,
                    )
                except Exception:
                    logger.warning("ヤフオク: 商品要素が見つかりません")
                    await browser.close()
                    return []

                links = await page.query_selector_all('a[href*="/auction/"]')
                logger.info(f"ヤフオク: {len(links)} 件のリンクを検出")

                seen_ids = set()

                for link in links:
                    try:
                        title = await link.inner_text()
                        # タイトルが空のリンク（画像リンク）はスキップ
                        if not title or not title.strip():
                            continue

                        href = await link.get_attribute("href")
                        if not href:
                            continue

                        # 商品ID（重複排除）
                        product_id = href.split("/")[-1]
                        if product_id in seen_ids:
                            continue
                        seen_ids.add(product_id)

                        # 親li要素から価格を取得
                        parent = await link.evaluate_handle(
                            "el => el.closest('li')"
                        )
                        parent_text = await parent.evaluate(
                            "el => el ? el.innerText : ''"
                        )

                        # 即決価格のみ抽出（入札中オークションは値上がりするため除外）
                        price = self._extract_buyout_price(parent_text)

                        # 即決がない＝入札制オークションはスキップ
                        if price <= 0:
                            continue

                        # タイトルは価格ブロックを除いた1行目を採用
                        clean_title = title.strip().split("\n")[0].strip()

                        product = Product(
                            id=f"yahoo_{product_id}",
                            title=clean_title,
                            price=price,
                            site_name=self.site_name,
                            url=href,
                            condition="ヤフオク即決",
                        )
                        products.append(product)

                        if len(products) >= max_items:
                            break

                    except Exception as e:
                        logger.debug(f"ヤフオク: 商品パース失敗 - {e}")
                        continue

                await browser.close()

            logger.info(f"ヤフオク: {keyword} で {len(products)} 件取得")
            return products

        except Exception as e:
            logger.error(f"ヤフオク Playwright エラー: {e}")
            return []

    @staticmethod
    def _extract_buyout_price(text: str) -> float:
        """
        ヤフオクのテキストから「即決価格」のみを抽出

        即決は今すぐ確定価格で買える。入札制オークション（現在価格のみ）は
        落札までに値上がりするため、せどりの仕入れ基準にできない → 0を返す。
        """
        import re

        buyout = re.search(r"即決\s*([0-9,]+)\s*円", text)
        if buyout:
            try:
                return float(buyout.group(1).replace(",", ""))
            except ValueError:
                pass
        return 0

    async def get_product_details(self, url: str) -> Optional[Product]:
        """商品詳細取得（未実装）"""
        return None
