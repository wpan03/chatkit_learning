from __future__ import annotations

import os
from typing import Literal

from chatkit.server import StreamingResult
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from .chat_server import chat_server
from .models import ScoredCustomerRecord
from .query import query_customers


class ChatMessage(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    messages: list[ChatMessage]
    max_results: int = Field(default=5, ge=1, le=20)


class ChatResponse(BaseModel):
    message: ChatMessage
    results: list[ScoredCustomerRecord]


app = FastAPI(title="Minimal ChatKit Data Query Agent")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:3000", "http://localhost:3000"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _last_user_message(messages: list[ChatMessage]) -> ChatMessage:
    for message in reversed(messages):
        if message.role == "user":
            return message
    raise HTTPException(status_code=400, detail="At least one user message is required")


def _format_dataset_answer(results: list[ScoredCustomerRecord]) -> str:
    if not results:
        return "No matching customers were found in the current dataset."

    lines = [f"I found {len(results)} matching customer(s):"]
    for row in results:
        lines.append(
            (
                f"- {row.name} ({row.segment}, {row.industry}) "
                f"ARR ${row.arr_usd:,.0f}, last active {row.last_active_date.isoformat()} "
                f"(score {row.match_score:.2f})"
            )
        )
    lines.append("These results are sourced only from backend/app/data/customers.json.")
    return "\n".join(lines)


@app.get("/health")
async def health() -> dict[str, bool]:
    return {"ok": True}


@app.post("/chat")
async def chat(request: ChatRequest) -> ChatResponse:
    user_message = _last_user_message(request.messages)
    results = query_customers(user_message.content, max_results=request.max_results)
    assistant_content = _format_dataset_answer(results)
    return ChatResponse(
        message=ChatMessage(role="assistant", content=assistant_content),
        results=results,
    )


@app.post("/chatkit")
async def chatkit_endpoint(request: Request) -> Response:
    if not os.getenv("OPENAI_API_KEY"):
        raise HTTPException(
            status_code=500,
            detail="OPENAI_API_KEY must be set before using /chatkit",
        )
    context = {"user_id": "local-dev-user"}
    result = await chat_server.process(await request.body(), context)
    if isinstance(result, StreamingResult):
        return StreamingResponse(result, media_type="text/event-stream")
    return Response(content=result.json, media_type="application/json")
