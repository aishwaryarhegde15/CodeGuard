from pydantic import BaseModel
from typing import List, Dict, Any, Optional

class SecurityIssue(BaseModel):
    type: str
    severity: str
    message: str
    line: Optional[int] = None

class SecurityAnalysisResponse(BaseModel):
    agent: str = "security"
    issues: List[SecurityIssue]
    summary: Dict[str, Any]
    error: Optional[str] = None
