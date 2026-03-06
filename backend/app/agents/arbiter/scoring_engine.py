from .severity_mapper import get_weight


class ScoringEngine:

    def calculate_score(self, agent_reports):
        total_penalty = 0.0

        for report in agent_reports:
            for issue in report.get("issues", []):
                severity = issue.get("severity", "Low")
                total_penalty += get_weight(severity)

        final_score = max(0, 10 - total_penalty)
        return round(final_score, 2)
