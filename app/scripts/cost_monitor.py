import os
import json
from datetime import datetime, timezone

LOG_FILE = os.path.join(os.getcwd(), "app", "logs", "model_calls.log")


def parse_log_line(line: str):
    try:
        return json.loads(line)
    except Exception:
        return None


def gather_today():
    if not os.path.exists(LOG_FILE):
        return {"calls": 0, "est_tokens": 0, "est_cost": 0.0, "actual_tokens": 0, "actual_cost": 0.0}

    today_ts = datetime.now(timezone.utc).date()
    calls = 0
    est_tokens = 0
    est_cost = 0.0
    actual_tokens = 0
    actual_cost = 0.0
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        for line in f:
            rec = parse_log_line(line.strip())
            if not rec:
                continue
            ts = rec.get("ts")
            if not ts:
                # skip entries w/o timestamp
                continue
            dt = datetime.fromtimestamp(ts, tz=timezone.utc).date()
            if dt != today_ts:
                continue
            calls += 1
            if rec.get("est_tokens"):
                est_tokens += rec.get("est_tokens", 0)
                est_cost += rec.get("est_cost", 0.0)
            if rec.get("actual_tokens"):
                actual_tokens += rec.get("actual_tokens", 0)
                actual_cost += rec.get("cost", 0.0)
    return {
        "calls": calls,
        "est_tokens": est_tokens,
        "est_cost": round(est_cost, 6),
        "actual_tokens": actual_tokens,
        "actual_cost": round(actual_cost, 6),
    }


if __name__ == "__main__":
    s = gather_today()
    print(json.dumps(s, ensure_ascii=False, indent=2))
