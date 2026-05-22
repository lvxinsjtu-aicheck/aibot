import os
import json
import time
from typing import Any, Dict, Optional

import httpx

# Simple DeepSeek client wrapper that logs calls for cost monitoring.
# Reads configuration from app/config/settings.json if exists, otherwise settings.example.json

BASE_DIR = os.path.join(os.getcwd(), "app")
LOG_DIR = os.path.join(BASE_DIR, "logs")
os.makedirs(LOG_DIR, exist_ok=True)
CALL_LOG = os.path.join(LOG_DIR, "model_calls.log")


def _load_settings() -> Dict[str, Any]:
    # Support encrypted settings: settings.json.enc
    from cryptography.fernet import Fernet

    cfg_dir = os.path.join(BASE_DIR, "config")
    enc_path = os.path.join(cfg_dir, "settings.json.enc")
    plain_path = os.path.join(cfg_dir, "settings.json")
    example_path = os.path.join(cfg_dir, "settings.example.json")

    # If encrypted config exists, attempt to decrypt using APP_SECRET_KEY or APP_SECRET_KEY_FILE
    if os.path.exists(enc_path):
        key = os.getenv("APP_SECRET_KEY")
        key_file = os.getenv("APP_SECRET_KEY_FILE")
        try:
            if key:
                f = Fernet(key.encode())
                with open(enc_path, "rb") as fenc:
                    data = f.decrypt(fenc.read())
                return json.loads(data)
            elif key_file and os.path.exists(key_file):
                with open(key_file, "rb") as kf:
                    k = kf.read()
                f = Fernet(k)
                with open(enc_path, "rb") as fenc:
                    data = f.decrypt(fenc.read())
                return json.loads(data)
        except Exception:
            # fall through to try plain files
            pass

    for p in [plain_path, example_path]:
        if os.path.exists(p):
            try:
                with open(p, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                continue
    return {}


SETTINGS = _load_settings()
DEEPSEEK_BASE = SETTINGS.get("deepseek", {}).get("base_url", "https://api.deepseek.com")
DEEPSEEK_KEY = os.getenv("DEEPSEEK_API_KEY", SETTINGS.get("deepseek", {}).get("api_key"))
COST_PER_TOKEN = SETTINGS.get("deepseek", {}).get("cost_per_token", 0.0000001)


def _log_call(record: Dict[str, Any]):
    record["ts"] = int(time.time())
    with open(CALL_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


async def call_model(prompt: str, model: str = "deepseek-v4-pro", max_tokens: int = 256) -> Dict[str, Any]:
    """Call DeepSeek remote API (placeholder). Logs token estimate and estimated cost.
    Returns response JSON. This function assumes a HTTP JSON API; adapt headers/params per actual API.
    """
    url = DEEPSEEK_BASE.rstrip("/") + "/v1/generate"
    headers = {"Authorization": f"Bearer {DEEPSEEK_KEY}"} if DEEPSEEK_KEY else {}
    payload = {"model": model, "prompt": prompt, "max_tokens": max_tokens}

    # Estimate tokens (rough): characters/4
    est_tokens = max(1, len(prompt) // 4 + max_tokens)
    est_cost = est_tokens * COST_PER_TOKEN

    # Log before call
    _log_call({"model": model, "est_tokens": est_tokens, "est_cost": est_cost, "prompt_len": len(prompt)})

    async with httpx.AsyncClient(timeout=30) as client:
        try:
            resp = await client.post(url, json=payload, headers=headers)
            resp.raise_for_status()
            data = resp.json()
            # If API returns token usage, augment log
            usage = data.get("usage") or {}
            actual_tokens = usage.get("total_tokens") if isinstance(usage, dict) else None
            if actual_tokens is not None:
                _log_call({"model": model, "actual_tokens": actual_tokens, "cost": actual_tokens * COST_PER_TOKEN})
            return data
        except Exception as e:
            _log_call({"model": model, "error": str(e)})
            raise
