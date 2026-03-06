from .aggregator import Aggregator
from .scoring_engine import ScoringEngine


class ArbiterService:

    def __init__(self):
        self.aggregator = Aggregator()
        self.scoring_engine = ScoringEngine()

    def evaluate(self, agent_outputs):
        aggregated = self.aggregator.aggregate(agent_outputs)

        final_score = self.scoring_engine.calculate_score(
            aggregated["agent_reports"]
        )

        return {
            "final_score": final_score,
            "agent_reports": aggregated["agent_reports"],
            "summary": f"Analysis completed with score {final_score}"
        }
