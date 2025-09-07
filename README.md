# Gideons AI Assistant (Local / Offline)

A **document‑aware** assistant for The Gideons International with session persistence and a branded Gradio UI.

![Demo UI](docs/demo.png)

## Features
- Local-first (no external API calls required)
- Document aware via simple data folder
- Optional session history (excluded from repo for privacy)
- Custom branding (logo + styles)

## Run Locally
```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
If needed, install the pinned development versions:
```bash
pip install \
  llama-index==0.10.43 \
  llama-index-core==0.10.43 \
  llama-index-llms-ollama==0.1.4 \
  llama-index-embeddings-ollama==0.1.3 \
  gradio==4.28.3 \
  chromadb==0.4.24
```
And ensure this import exists in `app.py`:
```python
from llama_index.embeddings.ollama import OllamaEmbedding
```

## Privacy & Disclaimer
- `sessions/` is deliberately **ignored** to avoid leaking testing conversations.
- `data/gideons_info.txt` contains **publicly available** information only.
- All organization info in this demo is from public internet sources.
