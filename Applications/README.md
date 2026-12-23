# AutoElectrical AI — application layer

This directory contains the first scaffold for a multi-agent automotive-electrical research system.

## Architecture

- **OpenAI coordinator**: receives the task, dispatches independent reviews, and synthesizes a final answer. The model name is configured with `OPENAI_MODEL`; availability of a particular GPT model depends on the OpenAI API account.
- **Kimi reviewer**: called through the official OpenAI-compatible Moonshot API.
- **NVIDIA Nemotron reviewer**: called through an OpenAI-compatible NVIDIA endpoint (NVIDIA API Catalog or a self-hosted NIM/vLLM endpoint).
- **MCP tools**: planned boundary for GitHub repository access and controlled document/source retrieval. MCP is not yet wired into this initial scaffold.
- **GitHub**: stores source documents, structured findings, provenance, and version history.

## Safety and evidence rules

1. Never invent connector numbers, pin numbers, wire colors, fuse IDs, or ECU terminal assignments.
2. Every technical claim must retain source URL, document title/revision, page or figure, and vehicle applicability.
3. Keep source facts, measured vehicle observations, and model inferences in separate fields.
4. Conflicting evidence must be marked as a conflict; do not silently select one variant.
5. API keys belong in environment variables or a local secret manager. Never commit `.env` or paste secrets into chat.
6. Model output is a research lead, not a verified factory fact. A human must approve evidence before it becomes canonical database content.

## First run

1. Copy `.env.example` to `.env` and fill in API credentials locally.
2. Install dependencies: `python -m pip install -r requirements.txt`.
3. Start the API: `uvicorn main:app --reload`.
4. Check `GET /health`; submit a task to `POST /analyze`.

The initial endpoint fans the same task out to configured model reviewers in parallel, then asks the OpenAI coordinator to reconcile their reports. This is a starting point, not yet a fully autonomous agent with repository write permissions or MCP tools.
