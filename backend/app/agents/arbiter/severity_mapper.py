SEVERITY_WEIGHTS = {
    "Low": 0.5,
    "Medium": 1.0,
    "High": 2.0,
    "Critical": 3.0
}


def get_weight(severity: str) -> float:
    return SEVERITY_WEIGHTS.get(severity, 1.0)
