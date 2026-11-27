"""
データベース初期化スクリプト

使用方法:
    python backend/db/init_db.py
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from .models import Base

# デフォルトは SQLite
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./kobutsushi.db")


def init_db():
    """データベースを初期化（テーブル作成）"""

    print(f"📦 Initializing database: {DATABASE_URL}")

    # PostgreSQL の場合、ドライバ設定が必要
    if DATABASE_URL.startswith("postgresql://"):
        DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg2://")

    engine = create_engine(DATABASE_URL, echo=True)

    # すべてのテーブルを作成
    Base.metadata.create_all(bind=engine)

    print("✅ Database initialized successfully!")
    print("   テーブル作成完了:")
    print("   - products")
    print("   - price_history")
    print("   - market_prices")
    print("   - analysis_cache")


if __name__ == "__main__":
    init_db()
