# Power Automate vs Devin チャットボット構築 比較

本ドキュメントでは、同一の「チャットボット（入力を受け取り LLM で応答を生成して返す）」を **Power Automate** と **Devin（コード実装: FastAPI）** で構築した場合の違いを整理しています。

- Power Automate 側の再現素材: [`power-automate/`](../power-automate/README.md)
- Devin 側の実装サンプル: [`chatbot/`](../chatbot/README.md)

---

## 総合比較表

| 観点 | Power Automate | Devin（コード実装 / FastAPI） |
| --- | --- | --- |
| **開発スタイル** | ノーコード / ローコード。ブラウザ上の GUI デザイナーでトリガー・アクションを接続し、式（`triggerBody()` 等）でデータを加工する。非エンジニアでも着手しやすい。 | AI ソフトウェアエンジニアに要件を指示し、Python / HTML 等のソースコードを自動生成・修正する。開発者はレビューと方針決定に集中できる。 |
| **連携** | Microsoft 365（Teams、Outlook、SharePoint、Excel 等）をはじめとする 1,000 以上の公式コネクタが OAuth 認証込みで即利用可能。 | 任意の REST API / SDK / DB / 社内システムと自由に連携可能。認証フローやリトライ処理はコードで実装する必要がある。 |
| **カスタマイズ性** | コネクタ仕様やフロー実行時間・配列操作・UI 表現に制約がある。独自 Web UI やストリーミング応答、複雑な状態管理は不向き。 | 制約がほぼない。独自チャット UI、会話履歴保持、RAG、ストリーミング応答、独自バリデーションやミドルウェア等を自在に実装可能。 |
| **テスト / バージョン管理** | GUI 操作が中心のため Git による差分レビューやユニットテスト自動化が難しい。環境移行には Power Platform ソリューション / ALM の整備が必要。 | Git / GitHub PR による差分レビューが標準。`pytest` でモック応答テストや CI 自動検証を組み込めるため品質担保と再現性が高い。 |
| **コスト** | Power Automate ライセンス（HTTP トリガー/アクション利用時は **Premium** ライセンスが必要）＋ Azure OpenAI / OpenAI の API 利用料。インフラ管理費は不要。 | Devin の利用料（ACU）＋ アプリのホスティング費（クラウド実行環境）＋ OpenAI API 利用料。小規模な常時稼働サーバーの保守運用が発生する。 |
| **適したユースケース** | ・Teams / Outlook / SharePoint 起点の業務チャット自動化<br>・情シスや業務部門が短時間で PoC・定型ワークフローを作る場合<br>・インフラ運用を避けたい場合 | ・独自の Web チャット UI や複雑な業務ロジックが必要な場合<br>・RAG / 外部 DB / 独自 API 連携など高度な拡張を見込む場合<br>・Git 管理・自動テスト・CI/CD で継続開発したい場合 |

---

## 観点別の補足

### 1. 開発スタイル
- **Power Automate**: フロー全体が視覚的に把握できる一方、アクション数が増えると式のデバッグや画面スクロールが煩雑になりやすい。
- **Devin**: 自然言語の要件からエンドポイント・UI・テスト・README まで一括で生成できる。修正指示も PR 単位で反復しやすい。

### 2. 連携と認証
- **Power Automate**: Teams メッセージ受信や SharePoint 書き込みなど、Microsoft 365 内の認証・権限制御をそのまま活かせる点が最大の強み。
- **Devin**: OpenAI API や社内 API など HTTP / SDK ベースの連携は柔軟だが、Microsoft 365 連携には Entra ID アプリ登録や Graph API 実装が必要になる。

### 3. テスト・バージョン管理・再現性
- **Power Automate**: 本リポジトリの `power-automate/definition.json` のように JSON エクスポート自体は可能だが、接続参照（Connection Reference）や環境依存値の差し替えが手作業になりやすい。
- **Devin**: `chatbot/tests/test_chat.py` のように API キー未設定時でも `pytest` でモック応答を自動検証でき、リグレッションを防ぎやすい。

### 4. 併用の考え方
二者択一ではなく、**入口（Teams / メール等の Microsoft 365 トリガー）を Power Automate で受け、複雑な推論・RAG・業務ロジックを Devin で構築した FastAPI サーバーへ HTTP 呼び出しする** ハイブリッド構成も実務では有効です。
