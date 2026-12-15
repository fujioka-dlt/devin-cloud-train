# Power Automate 式・アクション設定 コピペ集

Power Automate デザイナー上で手動構築・貼り付けを行う際に、そのままコピー＆ペーストして使える式と各アクションの設定値をまとめています。

---

## 1. トリガー: HTTP 要求の受信時 (`manual`)

- **メソッド**: `POST`
- **要求本文の JSON スキーマ**:

```json
{
  "type": "object",
  "properties": {
    "message": {
      "type": "string",
      "description": "ユーザーからのチャットメッセージ"
    },
    "system_prompt": {
      "type": "string",
      "description": "任意のシステムプロンプト（省略時は既定値を使用）"
    }
  },
  "required": [
    "message"
  ]
}
```

> **Teams トリガーに差し替える場合**
> 「Microsoft Teams - 新しいチャネル メッセージが追加されたとき」などを使う場合は、`triggerBody()?['message']` を `triggerBody()?['body']?['content']` に読み替えてください。

---

## 2. アクション 1: 作成 (`Compose_System_Prompt`)

リクエストに `system_prompt` が含まれない場合の既定プロンプトを設定します。

- **入力（式タブから貼り付け）**:

```text
coalesce(triggerBody()?['system_prompt'], 'あなたは親切で簡潔に回答する日本語のアシスタントです。')
```

---

## 3. アクション 2: HTTP (`HTTP`) — Azure OpenAI Chat Completions 呼び出し

- **メソッド**: `POST`
- **URI**（プレースホルダーを環境に合わせて置換）:

```text
https://<AZURE_OPENAI_RESOURCE_NAME>.openai.azure.com/openai/deployments/<AZURE_OPENAI_DEPLOYMENT_NAME>/chat/completions?api-version=2024-06-01
```

- **ヘッダー**:

| キー | 値 |
| --- | --- |
| `Content-Type` | `application/json` |
| `api-key` | `<AZURE_OPENAI_API_KEY>` |

- **本文**:

```json
{
  "messages": [
    {
      "role": "system",
      "content": "@{outputs('Compose_System_Prompt')}"
    },
    {
      "role": "user",
      "content": "@{triggerBody()?['message']}"
    }
  ],
  "temperature": 0.7,
  "max_tokens": 800
}
```

### 補足: Azure OpenAI コネクタを使う場合

標準の `HTTP` アクションの代わりに **Azure OpenAI Service コネクタ**（例: `Creates a completion for the chat message` / カスタムコネクタ）を使う場合は、以下のように式を貼り付けます。

- **System Message**: `outputs('Compose_System_Prompt')`
- **User Message**: `triggerBody()?['message']`
- **応答本文の取得**: `body('HTTP')` の部分を `body('<アクション名>')` に読み替えてください。

---

## 4. アクション 3: 作成 (`Compose_Reply`)

Azure OpenAI のレスポンス JSON からアシスタントの応答テキストだけを抽出します。

- **入力（式タブから貼り付け）**:

```text
coalesce(body('HTTP')?['choices']?[0]?['message']?['content'], '応答を生成できませんでした。')
```

---

## 5. アクション 4: 応答 (`Response`) — 正常終了時

- **状態コード**: `200`
- **ヘッダー**:

| キー | 値 |
| --- | --- |
| `Content-Type` | `application/json; charset=utf-8` |

- **本文**:

```json
{
  "reply": "@{outputs('Compose_Reply')}",
  "model": "@{coalesce(body('HTTP')?['model'], '<AZURE_OPENAI_DEPLOYMENT_NAME>')}",
  "usage": "@body('HTTP')?['usage']"
}
```

---

## 6. アクション 5: 応答 (`Response_Error`) — エラー時（任意）

`HTTP` アクションの「実行条件の構成」で **失敗しました** と **タイムアウトになりました** にチェックを入れて並列分岐として追加します。

- **状態コード**: `502`
- **ヘッダー**:

| キー | 値 |
| --- | --- |
| `Content-Type` | `application/json; charset=utf-8` |

- **本文**:

```json
{
  "error": "Azure OpenAI 呼び出しに失敗しました。",
  "details": "@body('HTTP')"
}
```

---

## よく使う式の早見表

| 用途 | 式 |
| --- | --- |
| リクエストの `message` を取得 | `triggerBody()?['message']` |
| リクエストの `system_prompt` を取得（既定値付き） | `coalesce(triggerBody()?['system_prompt'], 'あなたは親切で簡潔に回答する日本語のアシスタントです。')` |
| 直前アクション (`Compose_System_Prompt`) の出力を参照 | `outputs('Compose_System_Prompt')` |
| `HTTP` アクションの応答テキストを安全に取得 | `body('HTTP')?['choices']?[0]?['message']?['content']` |
| `HTTP` アクションのモデル名を取得 | `body('HTTP')?['model']` |
| `HTTP` アクションのトークン使用量オブジェクトを取得 | `body('HTTP')?['usage']` |
| 文字列の前後の空白を除去 | `trim(triggerBody()?['message'])` |
| 空文字チェック | `empty(trim(coalesce(triggerBody()?['message'], '')))` |
