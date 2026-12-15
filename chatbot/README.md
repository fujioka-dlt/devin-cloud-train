# Web チャットボット (FastAPI / Devin 側実装)

Power Automate との比較検証用として、Python + FastAPI で構築したシンプルな Web チャットボットです。

- `POST /chat`: 環境変数 `OPENAI_API_KEY` が設定されていれば OpenAI API を呼び出し、未設定時はモック応答を返します。
- `GET /`: `static/index.html` の最小限のチャット UI を配信します。
- `GET /health`: サーバー稼働状態と現在のモード（`openai` / `mock`）を返します。

## セットアップ手順

### 1. ディレクトリ移動と仮想環境の作成

```bash
cd chatbot
python -m venv .venv
```

仮想環境を有効化します。

- **Windows (PowerShell)**:
  ```powershell
  .\.venv\Scripts\Activate.ps1
  ```
- **Windows (Git Bash) / macOS / Linux**:
  ```bash
  source .venv/Scripts/activate   # Windows Git Bash の場合: source .venv/Scripts/activate
  ```

### 2. 依存パッケージのインストール

```bash
pip install -r requirements.txt
```

## 起動手順

### モックモードで起動（API キー不要）

```bash
uvicorn main:app --reload --port 8000
```

ブラウザで `http://127.0.0.1:8000` を開くとチャット UI が表示されます。

### OpenAI API モードで起動

環境変数 `OPENAI_API_KEY` を設定して起動します（モデルを変更したい場合は `OPENAI_MODEL` も指定可能、既定値 `gpt-4o-mini`）。

- **Windows (PowerShell)**:
  ```powershell
  $env:OPENAI_API_KEY="sk-..."
  uvicorn main:app --reload --port 8000
  ```
- **macOS / Linux / Git Bash**:
  ```bash
  export OPENAI_API_KEY="sk-..."
  uvicorn main:app --reload --port 8000
  ```

## API の動作確認例 (`curl`)

```bash
curl -X POST "http://127.0.0.1:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "こんにちは"}'
```

## テストの実行

`pytest` でモック応答・HTML 配信・バリデーションの自動テストを実行できます。

```bash
cd chatbot
pytest
```
