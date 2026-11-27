# 古物商向け相場監視ツール

中古PC・商品の相場監視と利益分析を自動化するツール。Claude Code（MCP統合）により、AI が販売対象物の判定と提案を行います。

## 特徴

- **複数サイト自動スクレイピング**: じゃんぱら、高く売れるドットコム、メルカリ等から並列収集
- **相場自動比較**: メルカリを基準に利益率を自動計算
- **Claude 統合**: MCP サーバーを通じて AI が検索・分析・提案を実行
- **汎用的設計**: PC 以外の商品にも対応可能

## プロジェクト構成

```
kobutsushi-scraper/
├── README.md
├── requirements.txt
├── .claude/
│   ├── mcp_servers.json        # MCP サーバー登録定義
│   └── CLAUDE.md               # プロジェクト運用ルール
├── backend/
│   ├── mcp_server.py           # MCP サーバーメイン
│   ├── api/
│   │   ├── __init__.py
│   │   ├── search.py           # search() ツール
│   │   ├── analyze.py          # analyze() ツール
│   │   ├── recommend.py        # recommend() ツール
│   │   └── market.py           # get_market_price() 等
│   ├── scrapers/
│   │   ├── __init__.py
│   │   ├── base.py             # スクレイパー基底クラス
│   │   ├── janpara.py          # じゃんぱら
│   │   ├── takakuuru.py        # 高く売れるドットコム
│   │   ├── mercari.py          # メルカリ
│   │   └── plugins/            # プラグイン型スクレイパー
│   ├── db/
│   │   ├── __init__.py
│   │   ├── models.py           # SQLAlchemy モデル定義
│   │   └── init_db.py          # DB 初期化
│   └── utils/
│       ├── logger.py
│       └── config.py
├── frontend/
│   ├── index.html              # Web UI（将来実装）
│   └── app.js
└── tests/
    └── test_scrapers.py
```

## セットアップ

### 1. 環境構築

```bash
cd ~/Documents/D/kobutsushi-scraper

# Python 仮想環境
python3 -m venv venv
source venv/bin/activate

# 依存ライブラリインストール
pip install -r requirements.txt
```

### 2. データベース初期化

```bash
python backend/db/init_db.py
```

### 3. MCP サーバー登録

`.claude/mcp_servers.json` に登録後、Claude Code で自動読み込み

### 4. MCP サーバー起動（テスト）

```bash
python backend/mcp_server.py
```

## 使用方法

### Claude Code からの呼び出し

```
ユーザー: 「MacBook Pro 2023 年モデル、相場より30%以上安いやつをピックアップして」

↓ Claude が自動実行

Claude: search("MacBook Pro 2023", product_type="PC", budget_range=[0, 200000])
        get_market_price("MacBook Pro 2023")
        recommend(condition_params={...})

↓ 結果提案

ユーザーへ: 購入リンク付きでおすすめ商品を提案
```

## 実装ロードマップ

### Phase 1: MVP（要検索・相場比較）
- [ ] MCP サーバーの基本構造
- [ ] search() ツール（メルカリ + じゃんぱら）
- [ ] get_market_price() ツール
- [ ] 基本的なスクレイピングモジュール

### Phase 2: 分析機能
- [ ] analyze() ツール（利益率計算）
- [ ] recommend() ツール（販売対象物判定）
- [ ] データベース履歴管理

### Phase 3: 市場分析・自動化
- [ ] trending() ツール（相場推移分析）
- [ ] 自動監視・アラート機能
- [ ] 複数商品一括評価

### Phase 4: UI・拡張
- [ ] Web ダッシュボード
- [ ] 複数商品カテゴリ対応
- [ ] Slack 通知連携

## 開発ガイドライン

### スクレイパー追加方法

新しいスクレイパーを追加する場合、`scrapers/base.py` の `ProductScraper` を継承：

```python
from scrapers.base import ProductScraper

class NewSiteScraper(ProductScraper):
    async def search(self, keyword: str) -> List[Product]:
        # 実装
        pass
```

### ツール追加方法

1. `api/` 配下に新規ファイル作成
2. MCP ツール関数を定義
3. `.claude/mcp_servers.json` に登録

## 今後の拡張

- [ ] 市場分析モデル（売れやすさ予測）
- [ ] 在庫管理システム連携
- [ ] 複数言語サイト対応
- [ ] 自動価格交渉ボット

---

**初版作成日**: 2026-11-27  
**主要コントリビュータ**: Cherry (古物商), Claude Code (MCP 実装・分析)
