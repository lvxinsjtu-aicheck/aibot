WeChat webhook receiver

Endpoints:
- `POST /wechat/upload` — form fields: `user_id`, file upload `file`. Returns immediate ack and enqueues processing.
- `GET /wechat/status/{user_id}` — returns the latest `positions_extracted.json` for the user if present.
- `POST /wechat/confirm` — form field: `user_id`; mark the extracted positions as confirmed.
- `GET /holdings/filebrowser` — simple browser UI for uploading holdings files or screenshots.
- `POST /holdings/upload` — form fields: `user_id`, file upload `file`. Upload and parse a holdings file or screenshot, then show a preview in Markdown.
- Image upload requires the Tesseract OCR engine installed on the machine, not just the Python package `pytesseract`.

Tesseract installation on Windows:
- Install from https://github.com/tesseract-ocr/tesseract/releases
- Add the Tesseract install folder to your system `PATH`, or set `TESSERACT_CMD` to the full path of `tesseract.exe`.
- Verify using `tesseract --version` in PowerShell.
- `GET /holdings/status/{user_id}` — returns the latest parsed holdings JSON for the user.

Run locally (development):

```pwsh
pip install -r app/requirements.txt
uvicorn app.webhook.app:app --reload --host 0.0.0.0 --port 8010
```

Docker:

```pwsh
cd app/webhook
docker build -t aibot-webhook .
docker run -p 8010:8010 aibot-webhook
```

The Docker image installs:
- `tesseract-ocr` (OCR engine)
- `tesseract-ocr-chi-sim` (Simplified Chinese language data)
- Python dependencies from `app/requirements.txt`

Background worker (RQ):

```pwsh
# ensure PYTHONPATH includes project root so import paths resolve
setx PYTHONPATH .
# run RQ worker listening to queue 'webhook'
rq worker -u redis://localhost:6379/0 webhook
```

Heartbeat log:
- The webhook app writes a heartbeat entry every 2 minutes to `app/logs/heartbeat.log`.
- Use this file to verify the service is alive and not stuck.

Notes:
- This uses Redis + RQ for durable background jobs; it's suitable for production.
- Requires `tesseract` installed on the host for OCR to work.

