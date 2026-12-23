"""Read-only MCP server scoped to one GitHub repository.

Run with: python -m mcp_server
Requires GITHUB_TOKEN with Contents: read permission for the configured repository.
"""
from __future__ import annotations

import base64
import os
from urllib.parse import quote

import httpx
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

load_dotenv()

OWNER, REPO = os.getenv("GITHUB_REPOSITORY", "17091988/AutoElectricalDatabase1").split("/", 1)
BRANCH = os.getenv("GITHUB_BRANCH", "main")
TOKEN = os.getenv("GITHUB_TOKEN")
API = "https://api.github.com"
mcp = FastMCP("AutoElectrical GitHub (read-only)")


def headers() -> dict[str, str]:
    if not TOKEN:
        raise RuntimeError("GITHUB_TOKEN is not configured.")
    return {
        "Authorization": f"Bearer {TOKEN}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }


@mcp.tool()
async def list_repository_directory(path: str = "") -> list[dict[str, str]]:
    """List files and folders at a path in the configured repository."""
    safe_path = quote(path.strip("/"), safe="/")
    url = f"{API}/repos/{OWNER}/{REPO}/contents/{safe_path}" if safe_path else f"{API}/repos/{OWNER}/{REPO}/contents"
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.get(url, headers=headers(), params={"ref": BRANCH})
        response.raise_for_status()
        data = response.json()
    if not isinstance(data, list):
        data = [data]
    return [
        {"name": item.get("name", ""), "type": item.get("type", ""), "path": item.get("path", ""), "html_url": item.get("html_url", "")}
        for item in data
    ]


@mcp.tool()
async def read_repository_file(path: str) -> str:
    """Read a UTF-8 text file from the configured repository. Read-only."""
    normalized = path.strip("/")
    if not normalized or normalized.startswith("../") or "/../" in normalized:
        raise ValueError("Invalid repository path.")
    url = f"{API}/repos/{OWNER}/{REPO}/contents/{quote(normalized, safe='/')}"
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.get(url, headers=headers(), params={"ref": BRANCH})
        response.raise_for_status()
        item = response.json()
    if item.get("type") != "file":
        raise ValueError("The requested path is not a file.")
    if item.get("encoding") == "base64" and item.get("content"):
        return base64.b64decode(item["content"]).decode("utf-8", errors="replace")
    download_url = item.get("download_url")
    if not download_url:
        raise ValueError("GitHub did not return file content.")
    async with httpx.AsyncClient(timeout=30) as client:
        raw = await client.get(download_url)
        raw.raise_for_status()
        return raw.text


if __name__ == "__main__":
    mcp.run(transport="stdio")
