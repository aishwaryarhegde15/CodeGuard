"""Quick validation script to verify all 4 agents work correctly without pytest."""
import asyncio, sys
sys.path.insert(0, '.')

from app.agents.syntax.service import SyntaxAgent
from app.agents.logic.service import LogicAgent
from app.agents.performance.service import PerformanceAgent
from app.agents.security.service import SecurityAgent

async def main():
    results = []

    # 1. Security - eval
    r = await SecurityAgent().analyze("eval('danger')")
    ok = any('eval' in i['message'].lower() for i in r.get('issues', []))
    results.append(('SecurityAgent  - eval detection  ', ok))

    # 2. Performance - nested loops
    code = "for i in range(10):\n    for j in range(10):\n        for k in range(10):\n            pass"
    r = await PerformanceAgent().analyze(code)
    ok = any('nested' in i['message'].lower() or 'o(' in i['message'].lower() or 'complexity' in i['message'].lower() for i in r.get('issues', []))
    results.append(('PerformanceAgent - nested loops  ', ok))

    # 3. Logic - constant condition
    code = "if True:\n    print('hello')"
    r = await LogicAgent().analyze(code)
    ok = any('constant' in i['message'].lower() for i in r.get('issues', []))
    results.append(('LogicAgent     - constant cond.  ', ok))

    # 4. Syntax - unused import
    code = 'import os\ndef greet():\n    return "Hello"'
    r = await SyntaxAgent().analyze(code)
    ok = any('unused import' in i['message'].lower() for i in r.get('issues', []))
    results.append(('SyntaxAgent    - unused import   ', ok))

    print("\nAgent Validation Results")
    print("=" * 45)
    for name, passed in results:
        status = "PASS" if passed else "FAIL"
        print(f"  [{status}]  {name}")
    all_pass = all(ok for _, ok in results)
    print("=" * 45)
    print(f"  Overall: {'ALL PASSED' if all_pass else 'SOME FAILED'}")
    sys.exit(0 if all_pass else 1)

asyncio.run(main())
