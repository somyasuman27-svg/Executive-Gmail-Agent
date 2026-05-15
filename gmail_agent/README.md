# Gmail AI Agent

A completely local AI-powered Gmail assistant using the `ollama` Python library and the `qwen3:latest` model.

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Make sure you have Ollama running locally with `qwen3:latest` pulled.
   ```bash
   ollama pull qwen3:latest
   ollama run qwen3:latest
   ```
3. Place your `credentials.json` from the Google Cloud Console in the root of the project.
4. Run the main file:
   ```bash
   python main.py
   ```
