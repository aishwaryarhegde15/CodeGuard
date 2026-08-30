from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
import httpx
import base64

router = APIRouter(prefix="/upload", tags=["Upload"])

class GithubImportRequest(BaseModel):
    repo_url: str  # e.g., "https://github.com/user/repo"
    file_path: str # e.g., "main.py"

@router.post("/")
async def upload_code_file(file: UploadFile = File(...)):
    if not file.filename.endswith(".py"):
        raise HTTPException(status_code=400, detail="Only Python files are supported currently")
        
    content = await file.read()
    try:
        code = content.decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="Ensure file is utf-8 encoded text")
        
    return {
        "status": "success",
        "filename": file.filename,
        "code": code
    }

@router.post("/github")
async def import_github_file(req: GithubImportRequest):
    """
    Imports a specific file from a public GitHub repository. 
    URL format expected: https://github.com/{owner}/{repo}
    """
    try:
        parts = req.repo_url.rstrip("/").split("/")
        owner, repo = parts[-2], parts[-1]
    except Exception:
         raise HTTPException(status_code=400, detail="Invalid GitHub URL")

    api_url = f"https://api.github.com/repos/{owner}/{repo}/contents/{req.file_path}"
    
    async with httpx.AsyncClient() as client:
        resp = await client.get(api_url)
        
    if resp.status_code != 200:
        raise HTTPException(status_code=404, detail="File not found in the repository or repo is private.")
        
    data = resp.json()
    if data.get("encoding") == "base64":
        code = base64.b64decode(data["content"]).decode("utf-8")
    else:
        raise HTTPException(status_code=400, detail="Unsupported file encoding from GitHub")

    return {
        "status": "success",
        "repo": req.repo_url,
        "file": req.file_path,
        "code": code
    }
