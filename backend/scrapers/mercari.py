"""
メルカリスクレイパー実装

メルカリの検索結果から商品情報を取得
"""

import asyncio
import httpx
from typing import List, Optional
from bs4 import BeautifulSoup
from .base import ProductScraper, Product
from backend.utils import get_logger

logger = get_logger(__name__)


class MercariScraper(ProductScraper):
    """メルカリスクレイパー"""

    site_name = "メルカリ"
    base_url = "https://jp.mercari.com/search"

    async def search(self, keyword: str) -> List[Product]:
        """
        メルカリで検索

        Args:
            keyword: 検索キーワード

        Returns:
            商品リスト
        """
        try:
            # メルカリのHTML取得（実装例）
            async with httpx.AsyncClient(timeout=10.0) as client:
                params = {
                    "keyword": keyword,
                    "category_root": "",  # PC: 101, Smartphone: 103
                    "sort_order": "new",
                }
                response = await client.get(self.base_url, params=params)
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

            # TODO: スペック解析
            return None

        except Exception as e:
            logger.error(f"メルカリ詳細取得エラー: {e}")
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

        # TODO: メルカリのHTML構造に合わせてパース
        # 例: <article> タグで商品を抽出
        items = soup.find_all("article", class_="items-box")

        for item in items:
            try:
                # 商品ID
                product_id = item.get("data-id", "")

                # タイトル
                title_elem = item.select_one("h2.items-box-name")
                title = title_elem.get_text(strip=True) if title_elem else ""

                # 価格
                price_elem = item.select_one("span.items-box-price")
                price_text = price_elem.get_text(strip=True) if price_elem else "0"
                price = float(price_text.replace("¥", "").replace(",", ""))

                # URL
                link = item.select_one("a")
                url = link.get("href", "") if link else ""

                # 商品情報
                product = Product(
                    id=f"mercari_{product_id}",
                    title=title,
                    price=price,
                    site_name=self.site_name,
                    url=url,
                    condition="未確認",  # メルカリから取得
                )
                products.append(product)

            except Exception as e:
                logger.warning(f"メルカリ: 商品パース失敗 - {e}")
                continue

        return products
