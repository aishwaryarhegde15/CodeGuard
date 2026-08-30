"""
GitHub Service — fetches repository file listings and raw file content
from the GitHub REST API for code review pipeline integration.
"""
import httpx
from typing import Optional, List, Dict, Any
from fastapi import HTTPException


GITHUB_API = "https://api.github.com"


def _parse_repo_path(repo_url: str) -> str:
    """Convert a github.com URL to an owner/repo path."""
    # Handle https://github.com/owner/repo and github.com/owner/repo
    url = repo_url.strip().rstrip("/")
    if "github.com/" in url:
        path = url.split("github.com/")[-1]
    else:
        path = url
    # Strip trailing .git if present
    if path.endswith(".git"):
        path = path[:-4]
    return path


async def list_repo_files(
    repo_url: str,
    path: str = "",
    token: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """
    List files and directories at `path` within a GitHub repository.

    Returns a list of dicts with keys: name, path, type, download_url, size
    """
    repo_path = _parse_repo_path(repo_url)
    api_url = f"{GITHUB_API}/repos/{repo_path}/contents/{path}"

    headers = {"Accept": "application/vnd.github.v3+json"}
    if token:
        headers["Authorization"] = f"token {token}"

    async with httpx.AsyncClient(timeout=15) as client:
        response = await client.get(api_url, headers=headers)

    if response.status_code == 404:
        raise HTTPException(status_code=404, detail=f"Repository or path not found: {repo_url}/{path}")
    if response.status_code == 401:
        raise HTTPException(status_code=401, detail="Invalid GitHub token or private repository")
    if response.status_code == 403:
        raise HTTPException(status_code=429, detail="GitHub API rate limit exceeded. Provide a token to increase limits.")
    if response.status_code != 200:
        raise HTTPException(status_code=502, detail=f"GitHub API error: {response.status_code}")

    data = response.json()

    # GitHub returns a list for directories, dict for a single file
    if isinstance(data, dict):
        data = [data]

    return [
        {
            "name": item.get("name"),
            "path": item.get("path"),
            "type": item.get("type"),  # "file" or "dir"
            "size": item.get("size", 0),
            "download_url": item.get("download_url"),
        }
        for item in data
    ]


async def fetch_file_content(download_url: str, token: Optional[str] = None) -> str:
    """Fetch raw content from a GitHub download URL."""
    headers = {}
    if token:
        headers["Authorization"] = f"token {token}"

    async with httpx.AsyncClient(timeout=15) as client:
        response = await client.get(download_url, headers=headers)

    if response.status_code != 200:
        raise HTTPException(status_code=502, detail=f"Failed to fetch file: {response.status_code}")

    return response.text


async def get_file_by_path(
    repo_url: str,
    file_path: str,
    token: Optional[str] = None,
) -> str:
    """Convenience function: fetch raw content of a file by its repo path."""
    items = await list_repo_files(repo_url, path=file_path, token=token)
    if not items or items[0]["type"] != "file":
        raise HTTPException(status_code=400, detail=f"Path '{file_path}' is not a file.")
    download_url = items[0]["download_url"]
    if not download_url:
        raise HTTPException(status_code=400, detail="File has no download URL (possibly a binary or too large).")
    return await fetch_file_content(download_url, token=token)
