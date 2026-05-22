"""Daily evaluation and report for simulation & champion-challenger results.
Produces a short JSON report under app/data/backups/daily_reports/YYYY-MM-DD.json
"""
import os
import json
from datetime import datetime

DATA_DIR = os.path.join(os.getcwd(), "app", "data")
REPORT_DIR = os.path.join(DATA_DIR, "backups", "daily_reports")


def gather_metrics():
    # Placeholder: gather basic metrics from simulation logs
    # In real implementation, read simulation run outputs
    return {
        "date": datetime.utcnow().isoformat(),
        "simulated_trades": 10,
        "sim_return": 0.0123,
        "max_drawdown": 0.05,
        "deep_calls": 5,
        "cost_estimate": 0.8
    }


def save_report(report: dict):
    os.makedirs(REPORT_DIR, exist_ok=True)
    filename = os.path.join(REPORT_DIR, f"{datetime.utcnow().date()}.json")
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    return filename


if __name__ == "__main__":
    report = gather_metrics()
    path = save_report(report)
    print("Saved report:", path)
