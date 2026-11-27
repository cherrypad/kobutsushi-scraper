# 古物商スクレイパー（せどり横断検索ツール）

中古品の**せどり**（安く仕入れて高く売る）を支援するツール。
メルカリの出品相場を基準に、ヤフオク・ラクマから**相場より安い同一商品**を横断検索し、
手数料を引いても利益が出る仕入れ候補を検出する。

Playwright（ヘッドレスブラウザ）で**実データ**を取得。モックデータは使わない。

## 仕組み

```
1. キーワード（機種名・型番）を入力
2. メルカリの出品を取得 → 相場（中央値）を計算  ← 売値の基準
3. ヤフオク・ラクマを横断検索 → 仕入れ候補を取得
4. 利益 = メルカリ相場 ×(1 - 手数料%) - 仕入価格
5. 目標利益を満たす候補を、商品ページURL付きで表示
```

## 対応サイト（実データ取得確認済み）

| サイト | 役割 | 状態 |
|--------|------|------|
| メルカリ | 売値相場の基準 | ✅ 稼働 |
| ラクマ | 仕入れ元 | ✅ 稼働 |
| ヤフオク | 仕入れ元（即決品のみ） | ✅ 稼働（即決在庫は少なめ） |
| じゃんぱら | - | ❌ スクレイピング不可（アクセス拒否） |

**次に追加予定の仕入れ元**: 楽天市場中古、Amazonマーケットプレイス、ソフマップ・ゲオ、PC工房・ドスパラ中古。
`backend/api/cross_search.py` の `SOURCE_SCRAPERS` にスクレイパーを登録すれば追加できる。

## セットアップ

```bash
cd kobutsushi-scraper
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
playwright install chromium
```

## 使い方

### 1. Web UI（Streamlit）

```bash
streamlit run app.py
```

→ http://localhost:8501

サイドバーで条件（キーワード・目標利益・手数料・予算・仕入れ元）を設定して「検索」。
候補はサイト名ラベルと商品ページへのリンク付きで表示される。

### 2. CLI（コマンドライン）

候補を商品ページURL付きで一覧出力する。

```bash
python search_cli.py "ThinkPad X1 Carbon Gen11"
python search_cli.py "MacBook Air M2 256GB" --profit 10000 --budget 100000
python search_cli.py "Surface Laptop 5" --sources ラクマ
```

| オプション | 説明 | デフォルト |
|-----------|------|-----------|
| `--profit` | 目標利益（円） | 5000 |
| `--fee` | 手数料+送料（%） | 10 |
| `--budget` | 予算上限（円） | 300000 |
| `--min-price` | 対象最低価格（円、小物除外） | 5000 |
| `--sources` | 仕入れ元サイト | ヤフオク ラクマ |

### 3. MCP（Claude Code から）

`backend/mcp_server.py` が `cross_search` ツールを公開。Claude Code に登録すれば
「ThinkPadの買い候補を出して」といった指示で Claude が直接呼び出せる。

```bash
python backend/mcp_server.py
```

## 精度を上げるコツ

- **具体的な機種名・型番で検索**（`カメラ` ✗ → `Canon EOS R6 Mark II` ○）
- 汎用的な語は相場が不安定になり「信頼度：低」の警告が出る
- **最低価格は5000以上**に（0にするとアクセサリが相場を汚染する）
- アクセサリ・部品（ケース/バッテリー/フィルター/ジャンク等）は自動除外
- 相場との差が極端に大きい候補は、世代違い・状態（ジャンク等）の可能性。**商品ページで必ず確認**

## 相場計算の信頼度

| 信頼度 | 条件 |
|--------|------|
| 高 | サンプル6件以上、価格のばらつき小 |
| 中 | サンプル3〜5件 |
| 低 | サンプル3件未満、またはばらつき大（警告表示） |

IQR（四分位範囲）で外れ値を除去し、安いアクセサリや1円スタートに相場が引っ張られないようにしている。

## 構成

```
kobutsushi-scraper/
├── app.py                        # Streamlit Web UI
├── search_cli.py                 # CLI（リンク付き候補出力）
├── backend/
│   ├── mcp_server.py             # MCP サーバー（cross_search 公開）
│   ├── api/
│   │   ├── cross_search.py       # 横断検索エンジン（SOURCE_SCRAPERS）
│   │   └── market_real.py        # 相場計算（IQR）・関連商品フィルタ
│   └── scrapers/
│       ├── base.py               # スクレイパー基底クラス
│       ├── playwright_mercari.py # メルカリ（相場基準）
│       ├── playwright_yahoo.py   # ヤフオク（即決）
│       └── playwright_rakuma.py  # ラクマ
└── requirements.txt
```

## 注意事項

- 表示される利益はあくまで試算。**最終判断は商品の状態・型番を実物確認してから**
- 相場は現在の出品ベース。実際の売却価格は変動する
- 各サイトの利用規約・古物営業法を遵守して利用すること

---

**GitHub**: https://github.com/cherrypad/kobutsushi-scraper
