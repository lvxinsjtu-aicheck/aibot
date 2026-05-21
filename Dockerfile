FROM python:3.9-slim
WORKDIR /app
COPY hello_world_hermes.py .
CMD ["python", "hello_world_hermes.py"]