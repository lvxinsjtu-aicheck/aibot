def detect_novelty(event: dict, recent_events: list=None) -> dict:
    """Detect novelty/burstiness. Placeholder simple rule: compare title with recent titles."""
    title = event.get("title", "").lower()
    recent = [r.get("title", "").lower() for r in (recent_events or [])]
    novel = 1.0 if not any(title == r for r in recent) else 0.0
    return {"novelty_score": novel}
