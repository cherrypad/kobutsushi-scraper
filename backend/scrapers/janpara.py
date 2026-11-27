"""
じゃんぱらスクレイパー実装

PC専門買取サイト「じゃんぱら」から商品情報を取得
"""

import asyncio
import httpx
from typing import List, Optional
from bs4 import BeautifulSoup
from .base import ProductScraper, Product
from backend.utils import get_logger

logger = get_logger(__name__)


class JanparaScraper(ProductScraper):
    """じゃんぱらスクレイパー"""

    site_name = "じゃんぱら"
    base_url = "https://www.janpara.co.jp/search"

    async def search(self, keyword: str) -> List[Product]:
        """
        じゃんぱらで検索

        Args:
            keyword: 検索キーワード

        Returns:
            商品リスト
        """
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                params = {
                    "keyword": keyword,
                    "category": "all",
                }
                headers = {
                    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
                }
                response = await client.get(
                    self.base_url, params=params, headers=headers
                )
                response.raise_for_status()

            products = await self._parse_search_results(response.text)
            logger.info(f"じゃんぱら: {keyword} で {len(products)} 件取得")
            return products

        except asyncio.TimeoutError:
            logger.error(f"じゃんぱら: {keyword} - タイムアウト")
            return []
        except Exception as e:
            logger.error(f"じゃんぱら: {keyword} - エラー: {e}")
            return []

    async def get_product_details(self, url: str) -> Optional[Product]:
        """
        商品詳細ページからスペックを取得

        Args:
            url: 商品ページURL

        Returns:
            詳細情報付き Product オブジェクト
        """
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url)
                response.raise_for_status()

            # TODO: スペック解析（CPU, RAM, ストレージなど）
            return None

        except Exception as e:
            logger.error(f"じゃんぱら詳細取得エラー: {e}")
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

        # TODO: じゃんぱらのHTML構造に合わせてパース
        # 例: class="item-list-box" で商品を抽出
        items = soup.find_all("div", class_="item-list-box")

        for item in items:
            try:
                # タイトル
                title_elem = item.select_one("h3.item-title")
                title = title_elem.get_text(strip=True) if title_elem else ""

                # 価格（買取価格）
                price_elem = item.select_one("span.item-price")
                price_text = price_elem.get_text(strip=True) if price_elem else "0"
                price = float(price_text.replace("¥", "").replace(",", ""))

                # URL
                link = item.select_one("a.item-link")
                url = link.get("href", "") if link else ""

                # スペック情報（表記されていれば）
                specs_text = item.select_one("p.item-specs")
                specs = specs_text.get_text(strip=True) if specs_text else ""

                # 商品情報
                product = Product(
                    id=f"janpara_{url.split('/')[-1]}",
                    title=title,
                    price=price,
                    site_name=self.site_name,
                    url=url,
                    description=specs,
                    condition="在庫確認が必要",
                )
                products.append(product)

            except Exception as e:
                logger.warning(f"じゃんぱら: 商品パース失敗 - {e}")
                continue

        return products
