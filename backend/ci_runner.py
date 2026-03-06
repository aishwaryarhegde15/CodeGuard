import sys
from app.orchestrator.review_orchestrator import ReviewOrchestrator

if __name__ == "__main__":
    with open(sys.argv[1], "r") as f:
        code = f.read()

    orchestrator = ReviewOrchestrator()
    result = orchestrator.run_sync(code)

    print(result)

    if result["final_score"] < 5:
        sys.exit(1)
