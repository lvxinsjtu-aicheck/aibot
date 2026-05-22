# SearXNG MCP (Python)

This MCP server provides a `search` tool backed by a SearXNG instance.

## Prerequisites
- Python 3.10+
- SearXNG running (Docker recommended)

## Configure
Set the SearXNG URL:
- `SEARXNG_URL` (default: http://localhost:8080)
- `SEARXNG_TIMEOUT` (default: 10 seconds)

## Install
```bash
pip install -r requirements.txt
```

## Run
```bash
python server.py
```

## Tools
- `search(query, categories?, language?, safesearch?, time_range?, limit=5)`
- `health()`
