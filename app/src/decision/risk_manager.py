def assess_risk(event_features: dict, positions: list) -> dict:
    """Simple risk assessment placeholder.
    Returns risk score 0-1 and allowed position fraction.
    """
    # naive rule: if event sentiment strongly negative and affects a held symbol, raise risk
    risk = 0.3
    if event_features.get("sentiment_score", 0) < -0.5:
        risk = 0.9
    return {"risk_score": risk, "max_fraction": max(0.0, 1.0 - risk)}
