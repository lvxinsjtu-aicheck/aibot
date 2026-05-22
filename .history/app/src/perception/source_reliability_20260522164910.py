def score_source(event: dict) -> dict:
    """Return a simple source reliability score.
    Placeholder: score 0-1 based on known source list.
    """
    source = event.get("source", "unknown").lower()
    trusted = ["reuters", "bloomberg", "xinhua", "caixin"]
    score = 1.0 if any(t in source for t in trusted) else 0.5
    return {"source_score": score}
