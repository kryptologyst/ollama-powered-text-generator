from fastapi import FastAPI
import requests
import os
from pydantic import BaseModel, Field

app = FastAPI()
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_URL = f"{OLLAMA_HOST}/api/generate"


class GenerateRequest(BaseModel):
    prompt: str = Field(..., description="User prompt")
    word_limit: int = Field(200, ge=1, le=2000, description="Approx target word count")
    model: str | None = Field(
        default=None, description="Local Ollama model, e.g. 'mistral:latest'"
    )
    temperature: float = Field(0.7, ge=0.0, le=2.0)


class GenerateResponse(BaseModel):
    response: str

@app.post("/generate/", response_model=GenerateResponse)
def generate_text(req: GenerateRequest):
    if not req.prompt or not req.prompt.strip():
        return {"response": "Please provide a prompt."}

    default_model = os.getenv("OLLAMA_MODEL")
    model = req.model or default_model
    if not model:
        return {
            "response": (
                "No model specified. Set 'model' in the request or set OLLAMA_MODEL env var."
            )
        }

    approx_num_predict = max(32, int(req.word_limit * 1.5)) if req.word_limit else -1
    prompt = (
        f"Write a clear, helpful response. Aim for ~{req.word_limit} words.\n\n"
        f"User prompt:\n{req.prompt.strip()}"
    )

    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,  # Keep non-streaming for API simplicity
        "options": {
            "temperature": float(req.temperature),
            "num_predict": approx_num_predict,
        },
    }

    try:
        resp = requests.post(OLLAMA_URL, json=payload, timeout=60)
        if resp.status_code == 200:
            return {"response": resp.json().get("response", "No content generated.")}
        return {"response": f"Error {resp.status_code}: {resp.text}"}
    except requests.exceptions.ConnectionError:
        return {
            "response": (
                f"Could not connect to Ollama at {OLLAMA_HOST}. "
                f"Is it running? Try: 'ollama run {model}'."
            )
        }
    except requests.exceptions.Timeout:
        return {"response": "Request to the model timed out. Try again or lower word limit."}
    except requests.RequestException as e:
        return {"response": f"Request failed: {e}"}

# Run with: uvicorn app:app --reload
