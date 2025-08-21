# AI-Powered Text Generator (Ollama + Gradio)

A simple, modern Gradio app to generate text using your local Ollama models. Pick a local model (e.g., `mistral:latest`, `deepseek-r1`, `llama3.1`, etc.), set word count and temperature, and stream the response in real-time.

## Features
- Local inference via Ollama (`/api/generate`)
- Streaming output for responsive UX
- Controls for language, target word count, temperature, and model
- Environment-configurable host and default model
- Clean Gradio Blocks UI with examples

## Requirements
- Python 3.10+
- Ollama running locally: https://ollama.com/
- A local model installed (e.g., `ollama pull mistral:latest`)

## Install
```bash
# From project root
pip install --upgrade gradio requests
```

## Environment Variables
- `OLLAMA_HOST` (default: `http://localhost:11434`)
  - Example: `export OLLAMA_HOST=http://127.0.0.1:11434`
- `OLLAMA_MODEL` (optional default model if you don’t select one in the UI)
  - Example: `export OLLAMA_MODEL=mistral:latest`

## Run
```bash
python text_generator.py
```
Gradio will print a local URL (e.g., http://127.0.0.1:7860). Open it in your browser.

In the UI:
- Type your prompt
- Select a local model (or set `OLLAMA_MODEL`)
- Adjust word count, temperature, and streaming
- Click Generate

If you see a message asking to “select a real local model,” either pick one in the dropdown or set `OLLAMA_MODEL`.

## Models
You can use any model available in your local Ollama. For example:
```bash
ollama pull mistral:latest
ollama pull deepseek-r1
ollama pull llama3.1
```
Then choose it in the dropdown or set `OLLAMA_MODEL`.

## Optional: FastAPI endpoint
There is a minimal example at `app.py` showing how to call Ollama from a FastAPI route. Run it with:
```bash
pip install fastapi uvicorn requests
uvicorn app:app --reload
```

## Publish to GitHub
Below are two options. If you have GitHub CLI, Option A is easiest.

### Option A: Using GitHub CLI (`gh`)
```bash
git init
git add .
git commit -m "Initial commit: Gradio + Ollama text generator"
# create a new private repo (change --private to --public if desired)
gh repo create your-username/ollama-text-generator --private --source=. --remote=origin --push
```

### Option B: Using plain git
1. Create a new repository on GitHub (empty, no README) named `ollama-text-generator`.
2. Then run locally:
```bash
git init
git add .
git commit -m "Initial commit: Gradio + Ollama text generator"
git branch -M main
git remote add origin git@github.com:your-username/ollama-text-generator.git
# or: https://github.com/your-username/ollama-text-generator.git
git push -u origin main
```

## Troubleshooting
- Connection error to Ollama:
  - Ensure Ollama is running and the host is correct: `echo $OLLAMA_HOST`
  - Try: `ollama run <model>` to verify the model is available.
- Timeouts:
  - Reduce target word count or ensure your model is properly set up.

## License
MIT
