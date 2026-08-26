def engineering_score(scores: dict[str, float]) -> float:
    """Engineering heuristic only; it is not a retention prediction."""
    positive = scores.get("immediacy", 0) + scores.get("visual_motion", 0) + scores.get("contradiction", 0) + scores.get("curiosity_gap", 0)
    return round(positive - .25 * scores.get("text_load", 0) - .2 * scores.get("visual_complexity", 0), 4)
