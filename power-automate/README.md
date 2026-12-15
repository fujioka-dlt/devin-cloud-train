# Power Automate チャットボット構築手順

`definition.json` と `expressions.md` を使って、**HTTP トリガー → Azure OpenAI で応答生成 → JSON 応答を返す** チャットボットフローを Power Automate 上に再現するための手順書です。

## 前提条件

- **Power Automate Premium ライセンス**（HTTP トリガーおよび HTTP アクションを使用するため）
- **Azure OpenAI Service** のリソースおよびデプロイ済みチャットモデル（例: `gpt-4o-mini` / `gpt-4o`）
  - リソース名（`<AZURE_OPENAI_RESOURCE_NAME>`）
  - デプロイ名（`<AZURE_OPENAI_DEPLOYMENT_NAME>`）
  - API キー（`<AZURE_OPENAI_API_KEY>`）

> **API キーの安全な管理について**
> 検証用途ではアクション内に直接入力しても動作しますが、本番運用では **Azure Key Vault コネクタ** または **Power Platform 環境変数（シークレット）** 経由で取得し、アクション設定の「セキュリティで保護された入力 / 出力」を有効にすることを推奨します。

---

## プレースホルダー一覧と差し替え箇所

`definition.json` には以下のプレースホルダーが含まれています。インポート前、またはインポート後のデザイナー上で実際の値に差し替えてください。

| プレースホルダー | 差し替え内容 | 確認場所（Azure Portal） |
| --- | --- | --- |
| `<AZURE_OPENAI_RESOURCE_NAME>` | Azure OpenAI リソース名（URL のサブドメイン部分） | Azure OpenAI リソース →「キーとエンドポイント」 |
| `<AZURE_OPENAI_DEPLOYMENT_NAME>` | デプロイしたモデル名（例: `gpt-4o-mini`） | Azure AI Foundry / Azure OpenAI Studio →「デプロイ」 |
| `<AZURE_OPENAI_API_KEY>` | Azure OpenAI の API キー | Azure OpenAI リソース →「キーとエンドポイント」 |
| `<CONNECTION_NAME_AZURE_OPENAI>` | 接続参照名（Azure OpenAI コネクタを使う場合のみ） | Power Automate →「接続」 |

---

## 構築方法 A: デザイナーでステップバイステップに作成（最も確実）

Power Automate の標準機能だけで確実に再現したい場合は、`expressions.md` を手元に開いて以下を実施します。

1. [Power Automate](https://make.powerautomate.com/) にサインインし、左メニューから **「作成」→「インスタント クラウド フロー」** をクリックします。
2. フロー名に `Azure OpenAI チャットボット` と入力し、トリガー一覧から **「HTTP 要求の受信時」** を選択して **「作成」** をクリックします。
3. **トリガー (`HTTP 要求の受信時`)** を開き、`expressions.md` セクション 1 の JSON スキーマを「要求本文の JSON スキーマ」に貼り付けます。
4. **「+ 新しいステップ」** を押し、**「作成 (データ操作)」** を追加してアクション名を `Compose_System_Prompt` に変更します。入力欄の **「式」タブ** に `expressions.md` セクション 2 の式を貼り付けて「OK」を押します。
5. **「+ 新しいステップ」** を押し、**「HTTP」** を追加します（アクション名は `HTTP` のまま）。`expressions.md` セクション 3 のメソッド・URI・ヘッダー・本文を設定し、`<AZURE_OPENAI_*>` を実際の値に差し替えます。
6. **「+ 新しいステップ」** を押し、**「作成 (データ操作)」** を追加してアクション名を `Compose_Reply` に変更します。入力欄の **「式」タブ** に `expressions.md` セクション 4 の式を貼り付けます。
7. **「+ 新しいステップ」** を押し、**「応答 (Request)」** を追加し、`expressions.md` セクション 5 の状態コード・ヘッダー・本文を設定します。
8. （任意）エラー応答も返したい場合は、`HTTP` アクションの下に並列分岐を追加し、`expressions.md` セクション 6 の設定で `Response_Error` を作成します。
9. 右上の **「保存」** をクリックします。保存すると、トリガーの **「HTTP POST の URL」** が自動生成されます。

---

## 構築方法 B: `definition.json` をインポート / 貼り付けで再現

### パターン 1: ソリューション / パッケージ経由でインポートする場合

1. Power Automate で空のインスタントフローを 1 つ作成し、**「エクスポート」→「パッケージ (.zip)」** でテンプレートとなる `.zip` をダウンロードします。
2. 解凍した中の `Microsoft.Flow/flows/<GUID>/definition.json` を、本リポジトリの `power-automate/definition.json` の内容で置き換え、プレースホルダーを環境値に置換します。
3. 再度 `.zip` に圧縮し、Power Automate の **「マイ フロー」→「インポート」→「パッケージのインポート (レガシ)」** からアップロードします。
4. インポート画面の「関連リソース」で接続（Azure OpenAI コネクタを使う場合）を自分のアカウントの接続に紐付けて **「インポート」** を実行します。

### パターン 2: デザイナーのコードビュー / クリップボードを活用する場合

- 新しい Power Automate デザイナーでは、各アクションの **「コード ピーク」** で JSON を確認できます。`definition.json` の `properties.definition.actions` 配下の各アクション定義を対応する設定欄へ転記・確認しながら組み立てると、式のタイプミスを防げます。

---

## コネクタ認証設定（Azure OpenAI コネクタを利用する場合）

`HTTP` アクションではなく **Azure OpenAI コネクタ**（またはカスタムコネクタ）を使用する場合は、以下の手順で接続を作成します。

1. Power Automate 左メニューの **「その他」→「接続」→「+ 新しい接続」** を開きます。
2. 対象コネクタ（Azure OpenAI Service / OpenAI 等）を検索して選択します。
3. 認証画面で以下を入力して **「作成」** をクリックします。
   - **エンドポイント**: `https://<AZURE_OPENAI_RESOURCE_NAME>.openai.azure.com`
   - **API キー**: `<AZURE_OPENAI_API_KEY>`（または Microsoft Entra ID 認証を選択）
4. フロー内のアクションの接続参照（`shared_azureopenai`）を、作成した接続に切り替えます。

---

## 動作確認方法

フロー保存後にトリガー画面へ表示される **HTTP POST の URL** に対して、`curl` でリクエストを送信します。

```bash
curl -X POST "<フローのHTTP POST URL>" \
  -H "Content-Type: application/json" \
  -d '{"message": "Power Automate と Devin の違いを一言で教えてください"}'
```

期待されるレスポンス例:

```json
{
  "reply": "Power Automate はノーコードで業務アプリ連携を自動化するツール、Devin はコードを書いて開発タスクを自律遂行する AI ソフトウェアエンジニアです。",
  "model": "gpt-4o-mini",
  "usage": {
    "prompt_tokens": 35,
    "completion_tokens": 48,
    "total_tokens": 83
  }
}
```
