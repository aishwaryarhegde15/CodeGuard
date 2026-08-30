from pydantic import BaseModel
from typing import List, Dict, Any, Optional

class PerformanceIssue(BaseModel):
    type: str # Nested loops, High complexity, Redundant operations
    severity: str
    message: str
    line: Optional[int] = None
    suggestion: Optional[str] = None

class PerformanceAnalysisResponse(BaseModel):
    agent: str = "performance"
    issues: List[PerformanceIssue]
    score: float # 0 to 100
    summary: Dict[str, Any]
    error: Optional[str] = None
