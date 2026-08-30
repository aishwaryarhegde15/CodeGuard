from pydantic import BaseModel
from typing import List, Dict, Any, Optional

class LogicIssue(BaseModel):
    type: str
    severity: str
    message: str
    line: Optional[int] = None

class LogicAnalysisResponse(BaseModel):
    agent: str = "logic"
    issues: List[LogicIssue]
    summary: Dict[str, Any]
    error: Optional[str] = None
