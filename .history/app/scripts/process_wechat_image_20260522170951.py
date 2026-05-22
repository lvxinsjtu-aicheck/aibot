"""Process a WeChat image (screenshot) to extract holdings via OCR, validate, and optionally use AI fallback.

Usage:
  python app/scripts/process_wechat_image.py <user_id> <image_path>

Workflow:
- Run OCR to extract text
- Try to parse positions (simple regex-based parser)
- Validate against positions schema
- If parsing low-confidence or invalid, call remote AI (DeepSeek) to parse structured JSON
- Save result to user's processed folder and print status

Note: This is a skeleton for integration with WeChat webhook that would deliver the image.
"""
import sys
import os
import re
import json
import asyncio
from typing import List, Dict

from app.src.services.ocr import ocr_image
from app.src.services.deepseek_client import call_model

BASE_USERS = os.path.join(os.getcwd(), "app", "data", "users")

POSITION_PATTERN = re.compile(r"([A-Za-z0-9\.]+)\s*[:,\-]?\s*(long|short)?\s*([0-9]+(?:\.[0-9]+)?)")


def parse_positions_from_text(text: str) -> List[Dict]:
    # naive parser: find lines with symbol and size
    results = []
    for m in POSITION_PATTERN.finditer(text):
        symbol = m.group(1)
        side = m.group(2) or "long"
        size = float(m.group(3))
        results.append({"symbol": symbol, "side": side, "size": size})
    return results


def validate_positions(pos_list: List[Dict]) -> bool:
    # basic validation: at least one entry and sizes positive
    if not pos_list:
        return False
    for p in pos_list:
        if p.get("size", 0) <= 0:
            return False
    return True


async def ai_parse_positions(text: str) -> List[Dict]:
    prompt = (
        "从下面的持仓截图文本中提取持仓条目，输出 JSON 数组，元素包含 symbol, side(long/short), size 数量：\n\n" + text
    )
    resp = await call_model(prompt, model="deepseek-v4-flash", max_tokens=256)
    # Expect the model to return a JSON in `text` or `choices` etc. Try to extract JSON block.
    body = ''
    if isinstance(resp, dict):
        # try common keys
        body = resp.get('text') or resp.get('result') or json.dumps(resp)
    else:
        body = str(resp)
    # extract first JSON array in body
    m = re.search(r"(\[\s*\{.*?\}\s*\])", body, re.S)
    if m:
        try:
            return json.loads(m.group(1))
        except Exception:
            pass
    # fallback: return empty
    return []


def save_positions_for_user(user_id: str, positions: List[Dict], meta: Dict):
    user_base = os.path.join(BASE_USERS, user_id)
    os.makedirs(user_base, exist_ok=True)
    processed = os.path.join(user_base, "processed")
    os.makedirs(processed, exist_ok=True)
    out = os.path.join(processed, "positions_extracted.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump({"positions": positions, "meta": meta}, f, ensure_ascii=False, indent=2)
    return out


async def main(argv):
    if len(argv) < 3:
        print("Usage: process_wechat_image.py <user_id> <image_path>")
        return
    user_id = argv[1]
    img = argv[2]
    text, conf = ocr_image(img)
    print("OCR confidence:", conf)
    print("OCR text:\n", text[:500])

    positions = parse_positions_from_text(text)
    valid = validate_positions(positions)
    meta = {"ocr_confidence": conf}
    if valid and conf >= 0.3:
        meta["method"] = "ocr"
        out = save_positions_for_user(user_id, positions, meta)
        print("Saved parsed positions to", out)
        return

    # fallback to AI parsing
    print("OCR parsing failed or low confidence, calling AI fallback...")
    ai_positions = await ai_parse_positions(text)
    if ai_positions:
        meta["method"] = "ai_fallback"
        out = save_positions_for_user(user_id, ai_positions, meta)
        print("Saved AI-parsed positions to", out)
        return

    meta["method"] = "unresolved"
    out = save_positions_for_user(user_id, positions, meta)
    print("No reliable parse; saved raw results to", out)


if __name__ == "__main__":
    asyncio.run(main(sys.argv))
