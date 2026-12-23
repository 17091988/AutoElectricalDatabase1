# Windows setup — AutoElectrical AI

This guide assumes Windows 10/11, PowerShell, and no local NVIDIA GPU. Model inference runs through hosted APIs.

## 1. Install prerequisites

Install:
- Python 3.12 (enable **Add python.exe to PATH**).
- Git for Windows.
- Visual Studio Code (optional, recommended).

Open PowerShell and verify:

```powershell
py --version
git --version
```

## 2. Clone the project

```powershell
git clone https://github.com/17091988/AutoElectricalDatabase1.git
cd AutoElectricalDatabase1\Applications
```

## 3. Create a virtual environment

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, run this once for the current user:
```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```
Then activate again.

## 4. Configure API credentials

```powershell
Copy-Item .env.example .env
notepad .env
```

Fill in credentials locally. Do not send API keys in chat, screenshots, GitHub issues, or commits.

- OpenAI: API key and a model ID enabled for your API project. A ChatGPT subscription does not automatically include API credits.
- Kimi: create a Moonshot API key. International base URL: `https://api.moonshot.ai/v1`.
- NVIDIA: create an API key in NVIDIA API Catalog, open the chosen Nemotron model card, and use the exact model ID and endpoint shown there. Hosted NVIDIA API Catalog base URL: `https://integrate.api.nvidia.com/v1`.
- GitHub: create a fine-grained personal access token restricted to this repository, with **Contents: Read-only** permission. The initial MCP server is intentionally read-only.

## 5. Start the API

```powershell
uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

Open `http://127.0.0.1:8000/health`. It should report which model credentials are configured.

## 6. Start the read-only GitHub MCP server

In a second PowerShell window:

```powershell
cd <path-to-clone>\Applications
.\.venv\Scripts\Activate.ps1
python -m mcp_server
```

This process uses stdio transport and is intended to be launched by an MCP-compatible host. It exposes only two tools: list a repository directory and read a repository file. It cannot commit, delete, or modify anything.

## 7. Current integration boundary

The FastAPI coordinator currently calls the three model APIs (once all credentials and model IDs are configured). The MCP server is a separate read-only process at this stage; the coordinator has not yet been wired as an MCP client. The next development step is to add an MCP client to the coordinator and pass only approved repository-reading tools to the agents.

## Security checklist

- Keep `.env` local; `.gitignore` excludes it.
- Never grant repository write access to the first read-only MCP token.
- Do not let model output automatically overwrite canonical pinout records.
- Keep source URL, document revision, page/figure, vehicle applicability, and confidence with each finding.
