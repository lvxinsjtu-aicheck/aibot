import os
import json
import requests
import asyncio

from app.scripts import process_wechat_image


def process_image_job(user_id: str, img_path: str) -> dict:
    """RQ worker job: process image, apply delta, and post callback if configured."""
    text, conf = process_wechat_image.ocr_image(img_path)
    positions = process_wechat_image.parse_positions_from_text(text)
    valid = process_wechat_image.validate_positions(positions)
    meta = {"ocr_confidence": conf}
    result = {}
    if valid and conf >= 0.3:
        meta["method"] = "ocr"
        out = process_wechat_image.save_positions_for_user(user_id, positions, meta)
        result = {"status": "ok", "method": "ocr", "file": out, "positions": positions}
    else:
        meta["method"] = "ai_fallback"
        ai_positions = asyncio.run(process_wechat_image.ai_parse_positions(text))
        if ai_positions:
            out = process_wechat_image.save_positions_for_user(user_id, ai_positions, meta)
            result = {"status": "ok", "method": "ai_fallback", "file": out, "positions": ai_positions}
        else:
            meta["method"] = "unresolved"
            out = process_wechat_image.save_positions_for_user(user_id, positions, meta)
            result = {"status": "unresolved", "file": out, "positions": positions}

    # apply delta and persist confirmed positions if changed
    diff = apply_delta(user_id, result.get("positions", []))
    result["diff"] = diff

    # send callback if user profile contains a callback URL
    try:
        profile = os.path.join(os.getcwd(), "app", "data", "users", user_id, "profile.json")
        if os.path.exists(profile):
            with open(profile, "r", encoding="utf-8") as f:
                prof = json.load(f)
            cb = prof.get("wechat_callback_url")
            if cb:
                requests.post(cb, json=result, timeout=5)
    except Exception:
        pass

    return result


def apply_delta(user_id: str, new_positions: list) -> dict:
    """Compare new_positions with last confirmed and persist if changed. Return diff."""
    confirmed_path = os.path.join(os.getcwd(), "app", "data", "users", user_id, "processed", "confirmed_positions.json")
    if os.path.exists(confirmed_path):
        with open(confirmed_path, "r", encoding="utf-8") as f:
            old = json.load(f).get("positions", [])
    else:
        old = []

    def key(p):
        return f"{p.get('symbol')}|{p.get('side')}"

    old_map = {key(p): p for p in old}
    new_map = {key(p): p for p in new_positions}

    added = []
    removed = []
    changed = []

    for k, v in new_map.items():
        if k not in old_map:
            added.append(v)
        else:
            if float(v.get("size", 0)) != float(old_map[k].get("size", 0)):
                changed.append({"old": old_map[k], "new": v})

    for k, v in old_map.items():
        if k not in new_map:
            removed.append(v)

    if added or removed or changed:
        os.makedirs(os.path.dirname(confirmed_path), exist_ok=True)
        with open(confirmed_path, "w", encoding="utf-8") as f:
            json.dump({"positions": new_positions}, f, ensure_ascii=False, indent=2)

    return {"added": added, "removed": removed, "changed": changed}
