# 古物商スクレイパー - Claude Code 運用ガイド

## プロジェクト概要

中古商品の相場監視・利益分析ツール。MCP サーバーとして Claude Code に統合される。

## 開発ルール

### 優先度

1. **MCP ツールの実装** - Claude が呼び出せることが最優先
2. **データ精度** - スクレイピング結果の正確性
3. **パフォーマンス** - 並列処理で複数サイト対応
4. UI は後付け

### テスト分担

- **Claude** : コード実装、ユニットテスト、ツール動作確認
- **Cherry** : 実際のスクレイピング動作確認、市場相場チェック

### コミットルール

- 機能ごと（1 ツール = 1 コミット）
- メッセージ: `feat: implement search() MCP tool` 形式
- 実装完了後は必ず MCP サーバーの動作確認

### ブランチ戦略

- `main` - 本番環境対応版
- `dev` - 開発版（MCP サーバーテスト）
- `feature/*` - 新機能開発

## MCP サーバー動作確認手順

```bash
cd ~/Documents/D/kobutsushi-scraper
source venv/bin/activate
python backend/mcp_server.py
```

別ターミナルで Claude Code から `search()` 等を呼び出してテスト。

## スクレイパー追加時の注意点

1. `scrapers/base.py` の `ProductScraper` を継承
2. `async def search()` を実装
3. 戻り値は `List[Product]` に統一
4. 例外処理は必須（サイトがダウン時など）

```python
class NewSiteScraper(ProductScraper):
    site_name = "新サイト"
    
    async def search(self, keyword: str) -> List[Product]:
        try:
            # スクレイピング処理
            pass
        except Exception as e:
            logger.error(f"{self.site_name} スクレイピング失敗: {e}")
            return []
```

## 環境変数（.env）

```
DATABASE_URL=sqlite:///./kobutsushi.db
# または PostgreSQL: postgresql://user:password@localhost/kobutsushi

LOG_LEVEL=INFO
MCP_PORT=8000

# スクレイパー設定
PROXY_URL=（オプション）
USER_AGENT=（オプション）
```

## 今後の拡張可能性

- [ ] 在庫管理ツールとの連携
- [ ] 市場価格予測モデル
- [ ] 自動価格交渉メール送信
- [ ] 複数店舗への同時出品

---

**最終更新**: 2026-11-27  
**MCP バージョン**: 1.0.1
