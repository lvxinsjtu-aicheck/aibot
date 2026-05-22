FROM python:3.11-slim

WORKDIR /workspace

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
       tesseract-ocr \
       tesseract-ocr-chi-sim \
       libtesseract-dev \
       libleptonica-dev \
       pkg-config \
    && rm -rf /var/lib/apt/lists/*

COPY app/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY app .

EXPOSE 8010

CMD ["python", "-m", "uvicorn", "app.webhook.app:app", "--host", "0.0.0.0", "--port", "8010"]
