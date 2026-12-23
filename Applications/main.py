"""Initial multi-agent research API scaffold.

This service deliberately does not write model output into the canonical vehicle
database. Evidence review and human approval are required before publication.
"""
from __future__ import annotations

import asyncio
import os
from typing import Any

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from openai import AsyncOpenAI
from pydantic import BaseModel, Field

load_dotenv()

app = FastAPI(title="AutoElectrical AI", version="0.1.0")


class AnalyzeRequest(BaseModel):
    task: str = Field(min_length=10, max_length=12000)
    vehicle: str | None = Field(default=None, max_length=500)


class AgentReport(BaseModel):
    agent: str
    status: str
    content: str


def client_from_env(api_key_name: str, base_url_name: str, default_base_url: str | None = None) -> AsyncOpenAI | None:
    api_key = os.getenv(api_key_name)
    base_url = os.getenv(base_url_name) or default_base_url
    if not api_key or not base_url:
        return None
    return AsyncOpenAI(api_key=api_key, base_url=base_url)


async def ask_agent(
    name: str,
    client: AsyncOpenAI | None,
    model: str | None,
    system_prompt: str,
    user_prompt: str,
) -> AgentReport:
    if client is None or not model:
        return AgentReport(agent=name, status="not_configured", content="Agent credentials, endpoint, or model are not configured.")
    try:
        response = await client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.1,
        )
        content = response.choices[0].message.content or ""
        return AgentReport(agent=name, status="ok", content=content)
    except Exception as exc:
        # Do not expose credentials or full request headers in API errors.
        return AgentReport(agent=name, status="error", content=f"Provider request failed: {type(exc).__name__}")


@app.get("/health")
async def health() -> dict[str, Any]:
    return {
        "status": "ok",
        "configured": {
            "openai": bool(os.getenv("OPENAI_API_KEY") and os.getenv("OPENAI_MODEL")),
            "kimi": bool(os.getenv("MOONSHOT_API_KEY") and os.getenv("KIMI_MODEL")),
            "nemotron": bool(os.getenv("NVIDIA_API_KEY") and os.getenv("NEMOTRON_MODEL") and os.getenv("NEMOTRON_BASE_URL")),
        },
        "mcp": "not_connected",
        "github_write": "disabled",
    }


@app.post("/analyze")
async def analyze(request: AnalyzeRequest) -> dict[str, Any]:
    openai_client = client_from_env("OPENAI_API_KEY", "OPENAI_BASE_URL", "https://api.openai.com/v1")
    kimi_client = client_from_env("MOONSHOT_API_KEY", "KIMI_BASE_URL", "https://api.moonshot.ai/v1")
    nemotron_client = client_from_env("NVIDIA_API_KEY", "NEMOTRON_BASE_URL")

    if openai_client is None or not os.getenv("OPENAI_MODEL"):
        raise HTTPException(status_code=503, detail="OpenAI coordinator is not configured. Set OPENAI_API_KEY and OPENAI_MODEL.")

    task = f"Vehicle: {request.vehicle or 'not specified'}\nTask: {request.task}"
    reviewer_prompt = (
        "Analyze the automotive electrical research task. Separate confirmed facts from hypotheses. "
        "Do not invent pin numbers, connector IDs, wire colors, fuse ratings, or vehicle applicability. "
        "For every claim that would need documentary proof, state the exact source/document/page needed. "
        "Flag missing vehicle details and conflicting variants."
    )
    reports = await asyncio.gather(
        ask_agent("Kimi", kimi_client, os.getenv("KIMI_MODEL"), reviewer_prompt, task),
        ask_agent("NVIDIA Nemotron", nemotron_client, os.getenv("NEMOTRON_MODEL"), reviewer_prompt, task),
    )

    coordinator_prompt = (
        "You are the lead automotive electrical research coordinator. Reconcile the independent reviews. "
        "Do not treat model agreement as documentary proof. Explicitly label verified, unverified, conflicting, "
        "and missing information. Never fabricate pinouts or wire colors. Return a structured report with "
        "vehicle applicability, findings, evidence required, conflicts, and next verification steps."
    )
    synthesis = await ask_agent(
        "OpenAI coordinator",
        openai_client,
        os.getenv("OPENAI_MODEL"),
        coordinator_prompt,
        task + "\n\nIndependent reviewer reports:\n" +
        "\n\n".join(f"[{r.agent} — {r.status}]\n{r.content}" for r in reports),
    )
    return {
        "status": "completed" if synthesis.status == "ok" else "partial",
        "vehicle": request.vehicle,
        "reviewers": [r.model_dump() for r in reports],
        "synthesis": synthesis.model_dump(),
        "publication": "not_published_human_approval_required",
    }
