def analyze_sentiment(event: dict) -> dict:
    """Very small local sentiment placeholder.
    Replace with real sentiment model or rules.
    """
    text = event.get("summary") or event.get("title", "")
    # naive heuristic
    lower = text.lower()
    score = 0.0
    if any(w in lower for w in ["涨", "上涨", "利好", "positive"]):
        score = 0.7
    elif any(w in lower for w in ["跌", "下跌", "利空", "negative"]):
        score = -0.7
    return {"sentiment_score": score}
