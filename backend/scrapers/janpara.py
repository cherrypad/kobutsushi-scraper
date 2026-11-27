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
        検索結果HTML をパース（モック実装：PC買取相場シミュレーション）

        Args:
            html: HTML コンテンツ

        Returns:
            商品リスト
        """
        # モック実装：じゃんぱらの買取価格相場
        mock_laptops = [
            {
                "id": "janpara_001",
                "title": "MacBook Pro 2023 M3 14inch 8GB",
                "price": 125000,
                "condition": "美品",
                "specs": "M3-Pro, 8GB RAM, 512GB SSD"
            },
            {
                "id": "janpara_002",
                "title": "Dell XPS 13 Plus Core i7 16GB",
                "price": 68000,
                "condition": "美品",
                "specs": "Core i7-1365U, 16GB RAM, 512GB SSD"
            },
            {
                "id": "janpara_003",
                "title": "MacBook Air M2 2022 256GB",
                "price": 85000,
                "condition": "良品",
                "specs": "M2, 8GB RAM, 256GB SSD"
            },
            {
                "id": "janpara_004",
                "title": "ThinkPad X1 Carbon Gen11 Core i7",
                "price": 65000,
                "condition": "良品",
                "specs": "Core i7-1365U, 32GB RAM, 512GB SSD"
            },
            {
                "id": "janpara_005",
                "title": "HP Pavilion 15 Ryzen 7 16GB",
                "price": 48000,
                "condition": "箱なし",
                "specs": "Ryzen 7-7730U, 16GB RAM, 512GB SSD"
            },
            {
                "id": "janpara_006",
                "title": "ASUS Vivobook 15 Core i7 32GB",
                "price": 62000,
                "condition": "良品",
                "specs": "Core i7-12650H, 32GB RAM, 512GB SSD"
            },
        ]

        products = []
        for item in mock_laptops:
            try:
                product = Product(
                    id=item["id"],
                    title=item["title"],
                    price=item["price"],
                    site_name=self.site_name,
                    url=f"https://www.janpara.co.jp/item/{item['id']}",
                    condition=item["condition"],
                    description=item["specs"],
                )
                products.append(product)
            except Exception as e:
                logger.warning(f"じゃんぱら: 商品パース失敗 - {e}")
                continue

        logger.info(f"じゃんぱら: {len(products)} 件のモックデータを返却")
        return products
