"""
メルカリ実スクレイパー

実際のメルカリ検索ページから動的にノートパソコンを取得
"""

import asyncio
import httpx
from typing import List
from bs4 import BeautifulSoup
from .base import ProductScraper, Product
from backend.utils import get_logger

logger = get_logger(__name__)


class RealMercariScraper(ProductScraper):
    """メルカリ実スクレイパー"""

    site_name = "メルカリ"
    base_url = "https://jp.mercari.com/search"

    async def search(self, keyword: str) -> List[Product]:
        """
        メルカリで実検索

        Args:
            keyword: 検索キーワード

        Returns:
            商品リスト
        """
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                params = {
                    "keyword": keyword,
                    "category_root": "101",  # PC/タブレット
                }
                headers = {
                    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
                }

                logger.info(f"メルカリ検索開始: {keyword}")
                response = await client.get(
                    self.base_url,
                    params=params,
                    headers=headers,
                    follow_redirects=True
                )
                response.raise_for_status()

            products = await self._parse_search_results(response.text)
            logger.info(f"メルカリ: {keyword} で {len(products)} 件取得")
            return products

        except asyncio.TimeoutError:
            logger.error(f"メルカリ: {keyword} - タイムアウト")
            return []
        except Exception as e:
            logger.error(f"メルカリ: {keyword} - エラー: {e}")
            return []

    async def get_product_details(self, url: str) -> Product:
        """商品詳細取得"""
        return None

    async def _parse_search_results(self, html: str) -> List[Product]:
        """
        検索結果HTML をパース

        Args:
            html: HTML コンテンツ

        Returns:
            商品リスト
        """
        products = []
        soup = BeautifulSoup(html, "html.parser")

        try:
            # メルカリのHTML構造（2024年時点）
            # script タグ内に JSON データがある場合が多い
            items = soup.find_all("div", class_="GuItem__container")

            for item in items:
                try:
                    # 商品リンク
                    link_elem = item.find("a", class_="GuItem__link")
                    if not link_elem:
                        continue

                    url = link_elem.get("href", "")
                    product_id = url.split("/")[-1] if url else ""

                    # タイトル
                    title_elem = item.find("span", class_="GuItemName__text")
                    title = title_elem.get_text(strip=True) if title_elem else ""

                    # 価格
                    price_elem = item.find("span", class_="GuItemPrice__price")
                    if price_elem:
                        price_text = price_elem.get_text(strip=True)
                        price_text = price_text.replace("¥", "").replace(",", "")
                        try:
                            price = float(price_text)
                        except ValueError:
                            continue
                    else:
                        continue

                    if not title or price <= 0:
                        continue

                    product = Product(
                        id=f"mercari_{product_id}",
                        title=title,
                        price=price,
                        site_name=self.site_name,
                        url=f"https://jp.mercari.com{url}" if url.startswith("/") else url,
                        condition="未確認",
                    )
                    products.append(product)

                except (AttributeError, ValueError) as e:
                    logger.debug(f"メルカリ: 商品パース失敗 - {e}")
                    continue

            logger.info(f"メルカリ: {len(products)} 件のデータを解析")
            return products

        except Exception as e:
            logger.error(f"メルカリ HTML パース失敗: {e}")
            return products
