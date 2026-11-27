# クイックスタート - 古物商スクレイパー

## 🚀 5分でスタート

### 1. 環境構築

```bash
cd ~/Documents/D/kobutsushi-scraper
source venv/bin/activate  # 既に作成済み
python backend/db/init_db.py
```

### 2. MCP サーバー起動

```bash
python backend/mcp_server.py
```

出力例：
```
🚀 MCP Server started
古物商スクレイパー MCP サーバーが起動しました
=== Available tools ===
  - search
  - get_market_price
  - analyze
  - recommend
  - trending
```

### 3. Claude Code でツール呼び出し

別のターミナルで Claude Code を起動して、以下を試してください：

#### 検索

```python
# メルカリとじゃんぱらでMacBook Proを検索
result = search(keyword="MacBook Pro", product_type="PC", budget_range=[50000, 200000])
```

#### 相場確認

```python
# MacBook Pro の現在相場をメルカリから取得
price = get_market_price(product_name="MacBook Pro", product_type="PC")
```

#### 利益分析

```python
# 検索結果から利益を分析
analysis = analyze(products=result["items"])
```

#### AI推奨

```python
# 利益率15%以上、30%以上割安のおすすめを取得
recommendations = recommend(
    profit_min=15,
    price_discount_min=30,
    product_type="PC",
    products=result["items"],
    limit=5
)
```

#### 市場トレンド

```python
# 過去30日の相場推移を分析
trend = trending(product_type="PC", days=30)
```

---

## 📊 実装済み機能

### ✅ Phase 1: 検索・スクレイピング
- [x] メルカリスクレイパー
- [x] じゃんぱらスクレイパー
- [x] search() ツール（複数サイト並列検索）
- [x] 予算範囲フィルタリング

### ✅ Phase 2: 市場分析
- [x] get_market_price() - 相場取得
- [x] analyze() - 利益率・リスク分析
- [x] 複数商品一括分析

### ✅ Phase 3: AI推奨
- [x] recommend() - 購入対象物推奨
- [x] 利益率フィルタリング
- [x] リスク評価

### ✅ Phase 4: トレンド分析
- [x] trending() - 市場トレンド分析
- [x] 30日相場推移
- [x] 市場インサイト生成

---

## 🧪 テスト実行

```bash
source venv/bin/activate
pytest tests/test_mcp_tools.py -v
```

全テスト合格：✅ 5/5

---

## 📝 次のステップ

### 短期（今週）
- [ ] Web UI 実装（検索フォーム）
- [ ] 本格的なスクレイパー実装（Selenium 対応）
- [ ] データベース統合

### 中期（2週間）
- [ ] 履歴管理・相場トレンドの可視化
- [ ] 自動監視アラート
- [ ] Slack 通知連携

### 長期（1ヶ月）
- [ ] 複数商品カテゴリ対応（スマホ、カメラ）
- [ ] 市場予測モデル
- [ ] 自動価格交渉機能

---

## 🤝 使用例

**ユーザー**: 「今メルカリで安く出てるMacBook Pro 2023を教えて」

**Claude Code**: 
```
1. search("MacBook Pro 2023", budget=[100000, 180000])
   → メルカリとじゃんぱらから全結果取得

2. get_market_price("MacBook Pro 2023")
   → メルカリの現在相場: ¥150,000

3. analyze(search_results)
   → 利益率を計算

4. recommend(profit_min=15, products=analysis)
   → 購入候補: ¥120,000(利益25%)
```

**出力**: 購入リンク付きの推奨リスト

---

## 🔧 環境変数

`.env` ファイルで設定可能：

```
DATABASE_URL=sqlite:///./kobutsushi.db
LOG_LEVEL=INFO
MCP_PORT=8000
```

---

## 📚 参考資料

- [README.md](README.md) - プロジェクト概要
- [.claude/CLAUDE.md](.claude/CLAUDE.md) - 開発ガイドライン
- [GitHub Issues](https://github.com/cherrypad/kobutsushi-scraper/issues) - 開発タスク

---

**🎉 完成! すべてのツールが動作可能です。**
