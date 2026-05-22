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
    # include cost summary
    try:
        from app.scripts.cost_monitor import gather_today as gather_costs
        cost = gather_costs()
    except Exception:
        cost = {"calls": 0, "est_tokens": 0, "est_cost": 0.0, "actual_tokens": 0, "actual_cost": 0.0}

    report = gather_metrics()
    report["cost_summary"] = cost
    path = save_report(report)
    print("Saved report:", path)
    # attempt to post to webhook if configured
    try:
        settings_path = os.path.join(os.getcwd(), "app", "config", "settings.json")
        webhook = None
        if os.path.exists(settings_path):
            with open(settings_path, "r", encoding="utf-8") as f:
                settings = json.load(f)
                webhook = settings.get("notifications", {}).get("webhook")
        webhook = webhook or os.getenv("WECHAT_WEBHOOK")
        if webhook:
            import httpx
            async def _post():
                async with httpx.AsyncClient(timeout=10) as client:
                    title = f"Daily Report {datetime.utcnow().date()}"
                    body = f"Sim trades: {report.get('simulated_trades')}, Return: {report.get('sim_return')}, Cost est: {report.get('cost_summary', {}).get('est_cost')}"
                    payload = {"msgtype": "text", "text": {"content": title + "\n" + body}}
                    await client.post(webhook, json=payload)
            import asyncio
            asyncio.run(_post())
        else:
            print("No webhook configured; report not sent.")
    except Exception as e:
        print("Failed to send webhook:", e)
