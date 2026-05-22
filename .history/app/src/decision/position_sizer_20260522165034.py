def size_position(risk_info: dict, confidence: float) -> dict:
    """Return suggested fraction of portfolio to deploy for this signal."""
    base = risk_info.get("max_fraction", 0.5)
    fraction = base * confidence
    return {"suggested_fraction": fraction}
