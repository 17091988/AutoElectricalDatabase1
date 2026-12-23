# AutoElectrical AI — application layer

This directory contains the first scaffold for a multi-agent automotive-electrical research system.

## Architecture

- **OpenAI coordinator**: receives the task, dispatches independent reviews, and synthesizes a final answer. The model name is configured with `OPENAI_MODEL`; availability of a particular model depends on the OpenAI API account.
- **Kimi reviewer**: called through the OpenAI-compatible Moonshot API.
- **NVIDIA Nemotron reviewer**: called through the NVIDIA API Catalog or a self-hosted NIM/vLLM endpoint. No local NVIDIA GPU is required when using a hosted endpoint.
- **MCP**: a separate read-only GitHub MCP server is provided in `mcp_server.py`. It is not yet wired into the coordinator.
- **GitHub**: stores source documents, structured findings, provenance, and version history.

## Evidence and safety rules

1. Never invent connector numbers, pin numbers, wire colors, fuse IDs, or ECU terminal assignments.
2. Every technical claim must retain source URL, document title/revision, page or figure, and vehicle applicability.
3. Keep source facts, measured vehicle observations, and model inferences in separate fields.
4. Conflicting evidence must be marked as a conflict; do not silently select one variant.
5. API keys belong in local environment variables or a secret manager. Never commit `.env`.
6. Model output is a research lead, not a verified factory fact. Human approval is required before publication.

## Windows setup

Follow [WINDOWS_SETUP.md](WINDOWS_SETUP.md).

## Initial status

- Multi-provider API orchestration scaffold: implemented.
- GitHub MCP read-only server: implemented as a separate stdio process.
- MCP client integration into the coordinator: pending.
- Automatic document ingestion, OCR, source indexing, and approval workflow: pending.
- GitHub write operations from agents: disabled by design until review/approval workflow exists.
