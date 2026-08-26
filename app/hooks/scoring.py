def engineering_score(scores: dict[str, float]) -> float:
    """Engineering heuristic only; it is not a retention prediction."""
    weights={"immediacy":1.20,"visual_motion":1.10,"curiosity_or_contradiction":1.00,"silent_comprehensibility":.85,"payoff_clarity":.95,"text_load":-.55,"visual_complexity":-.35}
    return round(sum(scores.get(name,0)*weight for name,weight in weights.items()),4)
