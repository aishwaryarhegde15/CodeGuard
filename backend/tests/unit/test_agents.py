import pytest
from app.agents.security.service import SecurityAgent
from app.agents.performance.service import PerformanceAgent
from app.agents.logic.service import LogicAgent
from app.agents.syntax.service import SyntaxAgent

# -------------------------------------
# Agent Unit Tests
# -------------------------------------

@pytest.mark.asyncio
async def test_security_agent_detects_eval():
    code = "eval('danger')"
    agent = SecurityAgent()
    result = await agent.analyze(code)
    issues = result.get("issues", [])
    assert any("eval" in issue["message"].lower() for issue in issues), f"Expected eval warning, got: {issues}"

@pytest.mark.asyncio
async def test_performance_agent_detects_nested_loops():
    code = """
for i in range(10):
    for j in range(10):
        for k in range(10):
            pass
"""
    agent = PerformanceAgent()
    result = await agent.analyze(code)
    issues = result.get("issues", [])
    assert any(
        "nested" in issue["message"].lower()
        or "complexity" in issue["message"].lower()
        or "o(" in issue["message"].lower()
        for issue in issues
    ), f"Expected nesting warning, got: {issues}"

@pytest.mark.asyncio
async def test_logic_agent_detects_constant_condition():
    code = """
if True:
    print('hello')
"""
    agent = LogicAgent()
    result = await agent.analyze(code)
    issues = result.get("issues", [])
    assert any("constant" in issue["message"].lower() for issue in issues), f"Expected constant condition warning, got: {issues}"

@pytest.mark.asyncio
async def test_syntax_agent_detects_unused_import():
    code = """
import os
def greet():
    return "Hello"
"""
    agent = SyntaxAgent()
    result = await agent.analyze(code)
    issues = result.get("issues", [])
    assert any("unused import" in issue["message"].lower() for issue in issues), f"Expected unused import warning, got: {issues}"
