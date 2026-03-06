class Aggregator:

    def aggregate(self, agent_outputs):
        total_issues = sum(len(report.get("issues", [])) for report in agent_outputs)

        return {
            "agent_reports": agent_outputs,
            "total_issues": total_issues
        }
