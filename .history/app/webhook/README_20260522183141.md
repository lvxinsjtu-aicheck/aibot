WeChat webhook receiver

Endpoints:
- `POST /wechat/upload` — form fields: `user_id`, file upload `file`. Returns immediate ack and enqueues processing.
- `GET /wechat/status/{user_id}` — returns the latest `positions_extracted.json` for the user if present.
- `POST /wechat/confirm` — form field: `user_id`; mark the extracted positions as confirmed.

Run locally (development):

```pwsh
pip install -r app/requirements.txt
uvicorn app.webhook.app:app --reload --host 0.0.0.0 --port 8000
```

Notes:
- This uses an in-memory asyncio queue; for production, replace with a durable queue (Redis/RQ/Celery).
- Requires `tesseract` installed on the host for OCR to work.
 
Run locally (development):

```pwsh
pip install -r app/requirements.txt
# start a local redis (example using Docker):
docker run -p 6379:6379 --name redis -d redis:7
uvicorn app.webhook.app:app --reload --host 0.0.0.0 --port 8000
```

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
 
