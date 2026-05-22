import os
import csv
import json
from pathlib import Path
from typing import List, Dict

from app.src.services.ocr import ocr_image


def _normalize_header(header: str) -> str:
    return header.strip().lower().replace(" ", "_").replace("%", "pct")


def parse_markdown_holdings(text: str) -> List[Dict]:
    lines = text.splitlines()
    table_lines = [line for line in lines if line.strip().startswith("|")]
    if len(table_lines) < 2:
        return []

    header_line = table_lines[0]
    headers = [h.strip() for h in header_line.split("|") if h.strip()]
    normalized = [_normalize_header(h) for h in headers]

    rows = []
    for line in table_lines[2:]:
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.split("|") if c.strip()]
        if len(cells) != len(normalized):
            continue
        row = {normalized[i]: cells[i] for i in range(len(normalized))}
        rows.append(row)
    return rows


def parse_csv_holdings(file_path: str) -> List[Dict]:
    with open(file_path, "r", encoding="utf-8-sig", errors="replace") as f:
        reader = csv.DictReader(f)
        parsed = []
        for row in reader:
            if not any(row.values()):
                continue
            parsed.append({k.strip(): v.strip() if isinstance(v, str) else v for k, v in row.items()})
    return parsed


def parse_image_holdings(file_path: str) -> List[Dict]:
    try:
        text, _ = ocr_image(file_path)
        return parse_markdown_holdings(text)
    except Exception as e:
        raise RuntimeError(f"OCR failed: {e}")


def parse_holdings_file(file_path: str) -> List[Dict]:
    ext = Path(file_path).suffix.lower()
    if ext in {".md", ".markdown"}:
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            return parse_markdown_holdings(f.read())
    if ext in {".csv", ".txt"}:
        return parse_csv_holdings(file_path)
    if ext in {".png", ".jpg", ".jpeg", ".bmp", ".gif", ".tiff"}:
        return parse_image_holdings(file_path)
    with open(file_path, "r", encoding="utf-8", errors="replace") as f:
        return parse_markdown_holdings(f.read())


def save_holdings_for_user(user_id: str, file_path: str, holdings: List[Dict], meta: Dict) -> str:
    base = Path(os.getcwd()) / "app" / "data" / "users" / user_id
    raw_dir = base / "holdings" / "raw"
    parsed_dir = base / "holdings" / "parsed"
    raw_dir.mkdir(parents=True, exist_ok=True)
    parsed_dir.mkdir(parents=True, exist_ok=True)

    dest_raw = raw_dir / Path(file_path).name
    if os.path.abspath(file_path) != os.path.abspath(dest_raw):
        with open(file_path, "rb") as src, open(dest_raw, "wb") as dst:
            dst.write(src.read())
    parsed_path = parsed_dir / "holdings.json"
    with open(parsed_path, "w", encoding="utf-8") as f:
        json.dump({"meta": meta, "holdings": holdings}, f, ensure_ascii=False, indent=2)
    return str(parsed_path)
