"""
スクレイパー基底クラス
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional, Dict, Any
from datetime import datetime


@dataclass
class Product:
    """スクレイピング結果の商品オブジェクト"""

    id: str
    title: str
    price: float
    site_name: str
    url: str
    image_url: Optional[str] = None
    condition: Optional[str] = None
    specs: Optional[Dict[str, Any]] = None
    description: Optional[str] = None
    in_stock: bool = True
    posted_at: Optional[datetime] = None


class ProductScraper(ABC):
    """スクレイパーの共通インターフェース"""

    site_name: str = ""

    @abstractmethod
    async def search(self, keyword: str) -> List[Product]:
        """
        キーワードで商品を検索

        Args:
            keyword: 検索キーワード

        Returns:
            Product オブジェクトのリスト
        """
        pass

    @abstractmethod
    async def get_product_details(self, url: str) -> Optional[Product]:
        """
        商品の詳細情報を取得

        Args:
            url: 商品ページのURL

        Returns:
            詳細情報が含まれた Product オブジェクト
        """
        pass

    async def parse_specs(self, html: str) -> Optional[Dict[str, Any]]:
        """
        スペック情報をパース（オーバーライド可能）

        Args:
            html: HTML コンテンツ

        Returns:
            スペック辞書
        """
        return None


# 商品種別ごとのスペック定義
PRODUCT_TYPE_SPECS = {
    "PC": ["CPU", "RAM", "Storage", "Display", "Condition", "Year"],
    "Smartphone": ["Model", "Storage", "RAM", "Condition", "Battery"],
    "Camera": ["Model", "Sensor", "Megapixel", "Lens", "Shutter Count"],
    "Other": [],
}
