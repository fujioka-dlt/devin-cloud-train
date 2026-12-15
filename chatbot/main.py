import os
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, field_validator

DEFAULT_SYSTEM_PROMPT = "あなたは親切で簡潔に回答する日本語のアシスタントです。"
DEFAULT_MODEL = "gpt-4o-mini"

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(
    title="Devin Web チャットボット",
    description="Power Automate と Devin の比較検証用 FastAPI チャットボット",
    version="0.1.0",
)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class ChatRequest(BaseModel):
    message: str
    system_prompt: str | None = None

    @field_validator("message")
    @classmethod
    def validate_message(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("message は空にできません。")
        return stripped


class ChatResponse(BaseModel):
    reply: str
    mode: Literal["openai", "mock"]
    model: str


def _get_api_key() -> str | None:
    key = os.getenv("OPENAI_API_KEY", "").strip()
    return key or None


def _build_mock_reply(message: str) -> str:
    return (
        f"【モック応答】「{message}」を受け取りました。"
        "環境変数 OPENAI_API_KEY を設定すると OpenAI API による応答に切り替わります。"
    )


async def _call_openai(message: str, system_prompt: str, api_key: str, model: str) -> str:
    from openai import AsyncOpenAI

    client = AsyncOpenAI(api_key=api_key)
    completion = await client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": message},
        ],
        temperature=0.7,
        max_tokens=800,
    )
    content = completion.choices[0].message.content
    return content or "応答を生成できませんでした。"


@app.get("/", include_in_schema=False)
async def serve_index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
async def health() -> dict[str, str]:
    mode = "openai" if _get_api_key() else "mock"
    return {"status": "ok", "mode": mode}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    api_key = _get_api_key()
    if not api_key:
        return ChatResponse(
            reply=_build_mock_reply(request.message),
            mode="mock",
            model="mock",
        )

    model = os.getenv("OPENAI_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL
    system_prompt = (request.system_prompt or "").strip() or DEFAULT_SYSTEM_PROMPT
    try:
        reply = await _call_openai(
            message=request.message,
            system_prompt=system_prompt,
            api_key=api_key,
            model=model,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"OpenAI API 呼び出しに失敗しました: {exc}",
        ) from exc

    return ChatResponse(reply=reply, mode="openai", model=model)
