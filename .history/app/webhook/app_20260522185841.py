import os
import shutil
import json
import asyncio
from datetime import datetime
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import JSONResponse, HTMLResponse, PlainTextResponse
import redis
from rq import Queue

from app.scripts import process_wechat_image
from app.src.services.holdings_parser import parse_holdings_file, save_holdings_for_user
from app.webhook.worker import apply_delta

BASE_USERS = os.path.join(os.getcwd(), "app", "data", "users")
HEARTBEAT_DIR = os.path.join(os.getcwd(), "app", "logs")
HEARTBEAT_FILE = os.path.join(HEARTBEAT_DIR, "heartbeat.log")
ERROR_LOG_FILE = os.path.join(HEARTBEAT_DIR, "holdings_errors.log")

app = FastAPI(title="WeChat Webhook Receiver")

# Redis / RQ setup
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
redis_conn = None
rq_queue = None


@app.on_event("startup")
async def startup_event():
    global redis_conn, rq_queue
    os.makedirs(BASE_USERS, exist_ok=True)
    os.makedirs(HEARTBEAT_DIR, exist_ok=True)
    redis_conn = redis.from_url(REDIS_URL)
    rq_queue = Queue("webhook", connection=redis_conn)
    asyncio.create_task(write_heartbeat())


async def write_heartbeat():
    while True:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            with open(HEARTBEAT_FILE, "a", encoding="utf-8") as f:
                f.write(f"[{timestamp}] heartbeat\n")
        except Exception:
            pass
        await asyncio.sleep(120)


def log_holdings_error(user_id: str, error: Exception):
    os.makedirs(HEARTBEAT_DIR, exist_ok=True)
    with open(ERROR_LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] user_id={user_id} error={type(error).__name__}: {error}\n")


def save_upload_file(user_id: str, upload: UploadFile) -> str:
    user_base = os.path.join(BASE_USERS, user_id)
    raw_dir = os.path.join(user_base, "raw")
    os.makedirs(raw_dir, exist_ok=True)
    dest = os.path.join(raw_dir, upload.filename)
    with open(dest, "wb") as f:
        shutil.copyfileobj(upload.file, f)
    return dest


@app.post("/wechat/upload")
async def wechat_upload(user_id: str = Form(...), file: UploadFile = File(...)):
    if not user_id:
        raise HTTPException(status_code=400, detail="user_id required")
    img_path = save_upload_file(user_id, file)
    # enqueue job to RQ
    try:
        rq_queue.enqueue("app.webhook.worker.process_image_job", user_id, img_path)
    except Exception:
        raise HTTPException(status_code=500, detail="enqueue failed")
    return JSONResponse({"status": "accepted", "user_id": user_id, "file": os.path.basename(img_path)})


@app.get("/wechat/status/{user_id}")
def wechat_status(user_id: str):
    user_base = os.path.join(BASE_USERS, user_id)
    processed = os.path.join(user_base, "processed", "positions_extracted.json")
    if os.path.exists(processed):
        with open(processed, "r", encoding="utf-8") as f:
            return JSONResponse(json.load(f))
    return JSONResponse({"status": "not_found"}, status_code=404)


@app.post("/wechat/confirm")
def wechat_confirm(user_id: str = Form(...)):
    # mark the positions_extracted.json as confirmed
    user_base = os.path.join(BASE_USERS, user_id)
    processed = os.path.join(user_base, "processed", "positions_extracted.json")
    if not os.path.exists(processed):
        raise HTTPException(status_code=404, detail="no extracted positions")
    with open(processed, "r", encoding="utf-8") as f:
        data = json.load(f)
    data.setdefault("meta", {})["confirmed"] = True
    with open(processed, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return JSONResponse({"status": "confirmed"})


@app.post("/wechat/sync/{user_id}")
def wechat_sync(user_id: str):
    # force apply delta using latest processed file
    user_base = os.path.join(BASE_USERS, user_id)
    processed = os.path.join(user_base, "processed", "positions_extracted.json")
    if not os.path.exists(processed):
        raise HTTPException(status_code=404, detail="no extracted positions")
    with open(processed, "r", encoding="utf-8") as f:
        data = json.load(f)
    positions = data.get("positions", [])
    diff = apply_delta(user_id, positions)
    return JSONResponse({"status": "synced", "diff": diff})


@app.get("/")
def root_page():
    html = """
    <html>
      <head><title>Webhook Service</title></head>
      <body>
        <h1>Webhook Service</h1>
        <p>Use the endpoints below:</p>
        <ul>
          <li><a href="/holdings/filebrowser">Holdings file upload page</a></li>
          <li><a href="/holdings/status/test_user">Holdings status (replace test_user)</a></li>
          <li><a href="/wechat/status/test_user">WeChat status (replace test_user)</a></li>
        </ul>
      </body>
    </html>
    """
    return HTMLResponse(html)


@app.get("/holdings/filebrowser")
def holdings_filebrowser():
    html = """
    <html>
      <head><title>Holdings File Upload</title></head>
      <body>
        <h1>Upload Holdings File</h1>
        <form action="/holdings/upload" method="post" enctype="multipart/form-data">
          <label>User ID: <input type="text" name="user_id" required></label><br><br>
          <label>File: <input type="file" name="file" accept=".md,.markdown,.csv,.txt,.png,.jpg,.jpeg,.bmp,.gif,.tiff" required></label><br><br>
          <button type="submit">Upload</button>
        </form>
        <p>Supported formats: Markdown table, CSV, text table, and screenshot images.</p>
      </body>
    </html>
    """
    return HTMLResponse(html)


def render_holdings_markdown(file_name: str, holdings: list, meta: dict) -> str:
    lines = [f"# Upload Result for {file_name}", "", f"Parsed count: {meta.get('parsed_count', 0)}", f"Source type: {meta.get('source', 'file')}", ""]
    if holdings:
        columns = list(holdings[0].keys())
        header = "| " + " | ".join(columns) + " |"
        separator = "| " + " | ".join(["---"] * len(columns)) + " |"
        lines.append(header)
        lines.append(separator)
        for item in holdings:
            row = "| " + " | ".join(str(item.get(col, "")) for col in columns) + " |"
            lines.append(row)
    else:
        lines.append("No holdings were detected in this upload.")
    lines.append("")
    lines.append("[Upload another file](/holdings/filebrowser)")
    return "\n".join(lines)


@app.post("/holdings/upload")
async def holdings_upload(user_id: str = Form(...), file: UploadFile = File(...)):
    if not user_id:
        raise HTTPException(status_code=400, detail="user_id required")
    user_base = os.path.join(BASE_USERS, user_id)
    raw_dir = os.path.join(user_base, "holdings", "raw")
    os.makedirs(raw_dir, exist_ok=True)
    saved_path = os.path.join(raw_dir, file.filename)
    try:
        with open(saved_path, "wb") as f:
            shutil.copyfileobj(file.file, f)

        holdings = parse_holdings_file(saved_path)
        ext = os.path.splitext(saved_path)[1].lower()
        source_type = "image" if ext in {".png", ".jpg", ".jpeg", ".bmp", ".gif", ".tiff"} else "file"
        meta = {"uploaded_file": file.filename, "parsed_count": len(holdings), "source": source_type}
        parsed_path = save_holdings_for_user(user_id, saved_path, holdings, meta)

        if source_type == "image":
            try:
                os.remove(saved_path)
            except Exception:
                pass

        return PlainTextResponse(render_holdings_markdown(file.filename, holdings, meta), media_type="text/markdown")
    except Exception as exc:
        log_holdings_error(user_id, exc)
        error_markdown = f"# Upload Failed\n\nAn error occurred while processing the upload.\n\n**Error:** {type(exc).__name__}: {exc}\n\nPlease check that the file is a supported holdings file or image, and that tesseract OCR is installed if using an image.\n"
        return PlainTextResponse(error_markdown, media_type="text/markdown", status_code=500)


@app.get("/holdings/status/{user_id}")
def holdings_status(user_id: str):
    parsed_path = os.path.join(BASE_USERS, user_id, "holdings", "parsed", "holdings.json")
    if os.path.exists(parsed_path):
        with open(parsed_path, "r", encoding="utf-8") as f:
            return JSONResponse(json.load(f))
    return JSONResponse({"status": "not_found"}, status_code=404)
