def link_entities(event: dict) -> dict:
    """Simple entity extraction placeholder. Extract uppercase tokens or known tickers."""
    text = (event.get("summary") or event.get("title") or "")
    entities = []
    # naive: split and pick tokens that look like tickers (all uppercase, len<=5)
    for tok in text.split():
        if tok.isupper() and 1 < len(tok) <= 5:
            entities.append(tok)
    return {"entities": entities}
