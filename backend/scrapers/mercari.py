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
        検索結果HTML をパース（モック実装：実データを用いたシミュレーション）

        Args:
            html: HTML コンテンツ

        Returns:
            商品リスト
        """
        # モック実装：じゃんぱらなど買取業者の買取価格（相場より安い）
        # search() は仕入価格を返す
        mock_laptops = [
            {
                "id": "mercari_001",
                "title": "MacBook Pro 2023 M3 14inch 8GB",
                "price": 125000,  # 仕入価格（相場155000より安い）
                "condition": "美品",
                "description": "傷なし、箱あり"
            },
            {
                "id": "mercari_002",
                "title": "Dell XPS 13 Plus Core i7 16GB",
                "price": 68000,  # 仕入価格（相場95000より安い）
                "condition": "美品",
                "description": "ほぼ未使用"
            },
            {
                "id": "mercari_003",
                "title": "MacBook Air M2 2022 256GB",
                "price": 85000,  # 仕入価格（相場110000より安い）
                "condition": "良品",
                "description": "軽い傷あり"
            },
            {
                "id": "mercari_004",
                "title": "ThinkPad X1 Carbon Gen11 Core i7",
                "price": 65000,  # 仕入価格（相場85000より安い）
                "condition": "良品",
                "description": "キーボード未使用"
            },
            {
                "id": "mercari_005",
                "title": "HP Pavilion 15 Ryzen 7 16GB",
                "price": 48000,  # 仕入価格（相場65000より安い）
                "condition": "箱なし",
                "description": "正常動作確認済み"
            },
            {
                "id": "mercari_006",
                "title": "Lenovo IdeaPad Pro 14 Core i5",
                "price": 55000,  # 仕入価格（相場72000より安い）
                "condition": "美品",
                "description": "キズ少ない"
            },
            {
                "id": "mercari_007",
                "title": "ASUS Vivobook 15 Core i7 32GB",
                "price": 62000,  # 仕入価格（相場88000より安い）
                "condition": "良品",
                "description": "動作確認済み"
            },
            {
                "id": "mercari_008",
                "title": "MacBook Pro 2022 M2 16GB",
                "price": 110000,  # 仕入価格（相場135000より安い）
                "condition": "美品",
                "description": "保護フィルム付き"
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
                    url=f"https://jp.mercari.com/item/{item['id']}",
                    condition=item["condition"],
                    description=item["description"],
                )
                products.append(product)
            except Exception as e:
                logger.warning(f"メルカリ: 商品パース失敗 - {e}")
                continue

        logger.info(f"メルカリ: {len(products)} 件のモックデータを返却")
        return products
