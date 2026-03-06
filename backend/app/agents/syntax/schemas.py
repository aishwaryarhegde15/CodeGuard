from pydantic import BaseModel
from typing import List, Dict, Any

class SyntaxIssue(BaseModel):
    line: int
    message: str
    severity: str

class SyntaxResult(BaseModel):
    agent: str = "syntax"
    issues: List[SyntaxIssue]
    summary: Dict[str, Any]
