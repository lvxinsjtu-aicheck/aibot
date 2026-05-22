import os
import shutil
import asyncio
import json
from fastapi import FastAPI, File, UploadFile, Form, BackgroundTasks, HTTPException
from fastapi.responses import JSONResponse
from typing import Dict

from app.scripts import process_wechat_image

BASE_USERS = os.path.join(os.getcwd(), "app", "data", "users")

app = FastAPI(title="WeChat Webhook Receiver")

# simple in-memory queue for background processing
queue: asyncio.Queue = asyncio.Queue()


async def worker_loop():
    while True:
        item = await queue.get()
        try:
            user_id = item["user_id"]
            img_path = item["img_path"]
            # call processing script main logic
            # reuse functions from process_wechat_image module
            text, conf = process_wechat_image.ocr_image(img_path)
            positions = process_wechat_image.parse_positions_from_text(text)
            valid = process_wechat_image.validate_positions(positions)
            meta = {"ocr_confidence": conf}
            if valid and conf >= 0.3:
                meta["method"] = "ocr"
                out = process_wechat_image.save_positions_for_user(user_id, positions, meta)
            else:
                meta["method"] = "ai_fallback"
                ai_positions = await process_wechat_image.ai_parse_positions(text)
                if ai_positions:
                    out = process_wechat_image.save_positions_for_user(user_id, ai_positions, meta)
                else:
                    meta["method"] = "unresolved"
                    out = process_wechat_image.save_positions_for_user(user_id, positions, meta)
            # optionally, could send a webhook back to user here
        except Exception:
            pass
        finally:
            queue.task_done()


@app.on_event("startup")
async def startup_event():
    # ensure users base exists
    os.makedirs(BASE_USERS, exist_ok=True)
    # start worker
    loop = asyncio.get_event_loop()
    loop.create_task(worker_loop())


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
    # quick ack: save file and enqueue
    if not user_id:
        raise HTTPException(status_code=400, detail="user_id required")
    img_path = save_upload_file(user_id, file)
    await queue.put({"user_id": user_id, "img_path": img_path})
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
