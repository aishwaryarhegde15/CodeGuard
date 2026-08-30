from pydantic import BaseModel
from typing import List, Dict, Any, Optional

class SyntaxIssue(BaseModel):
    type: str
    severity: str
    message: str
    line: Optional[int] = None

class SyntaxAnalysisResponse(BaseModel):
    agent: str = "syntax"
    issues: List[SyntaxIssue]
    summary: Dict[str, Any]
    error: Optional[str] = None
