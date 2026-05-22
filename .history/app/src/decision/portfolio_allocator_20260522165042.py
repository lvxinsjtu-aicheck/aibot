def allocate_portfolio(signals: list, current_positions: list) -> dict:
    """Naive allocator: returns ranked list of allocations per symbol."""
    allocations = []
    for s in signals:
        allocations.append({"symbol": s.get("symbol"), "weight": s.get("suggested_fraction", 0.0)})
    return {"allocations": allocations}
