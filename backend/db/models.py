"""
データベースモデル定義
"""

from datetime import datetime
from sqlalchemy import Column, String, Float, Integer, DateTime, Text, Boolean, Index
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class Product(Base):
    """商品情報"""
    __tablename__ = "products"

    id = Column(String(255), primary_key=True)
    title = Column(String(255), nullable=False)
    product_type = Column(String(50), nullable=False)  # PC, Smartphone, Camera等

    # スペック
    specs = Column(Text)  # JSON形式で保存
    condition = Column(String(50))  # 新品, 美品, 良品, 箱なし等

    # 基本情報
    url = Column(String(1000))
    image_url = Column(String(1000))
    description = Column(Text)

    # サイト情報
    site_name = Column(String(100), nullable=False)  # じゃんぱら, メルカリ等
    site_product_id = Column(String(255))

    # 価格情報
    current_price = Column(Float)
    list_price = Column(Float)

    # 状態
    in_stock = Column(Boolean, default=True)
    posted_at = Column(DateTime)

    # メタデータ
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    scraped_at = Column(DateTime, default=datetime.utcnow)

    # インデックス
    __table_args__ = (
        Index('idx_product_type_site', 'product_type', 'site_name'),
        Index('idx_title', 'title'),
        Index('idx_created_at', 'created_at'),
    )


class PriceHistory(Base):
    """価格履歴"""
    __tablename__ = "price_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(String(255), nullable=False)
    site_name = Column(String(100), nullable=False)

    price = Column(Float)
    in_stock = Column(Boolean)

    recorded_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index('idx_product_history', 'product_id', 'site_name', 'recorded_at'),
    )


class MarketPrice(Base):
    """市場相場（メルカリなどの基準相場）"""
    __tablename__ = "market_prices"

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_name = Column(String(255), nullable=False)
    product_type = Column(String(50), nullable=False)

    # 相場情報
    avg_price = Column(Float)
    min_price = Column(Float)
    max_price = Column(Float)
    median_price = Column(Float)

    # 出品数
    listing_count = Column(Integer)
    sold_count = Column(Integer)

    # 基準サイト
    source_site = Column(String(100))  # メルカリ, ラクウルなど

    calculated_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        Index('idx_market_product', 'product_name', 'product_type'),
    )


class AnalysisCache(Base):
    """分析結果キャッシュ"""
    __tablename__ = "analysis_cache"

    id = Column(Integer, primary_key=True, autoincrement=True)

    # クエリ情報
    query_hash = Column(String(64), unique=True)
    query_params = Column(Text)  # JSON

    # 分析結果
    result_data = Column(Text)  # JSON

    # キャッシュ有効期限
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime)
