# Run the webhook service on port 8010
Set-Location -Path "$(Split-Path -Parent $MyInvocation.MyCommand.Definition)\..\.."
python -m pip install -r app\requirements.txt
python -m uvicorn app.webhook.app:app --reload --host 127.0.0.1 --port 8010
