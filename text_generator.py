import requests
import gradio as gr

import os
import json
from typing import Generator

# Ollama API URL (configurable via env)
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_GENERATE_URL = f"{OLLAMA_HOST}/api/generate"

def generate_text(
    prompt: str,
    language: str = "English",
    word_limit: int = 200,
    model: str | None = None,
    temperature: float = 0.7,
    stream: bool = True,
) -> Generator[str, None, str] | str:
    """
    Call Ollama's /api/generate endpoint to produce text.

    When stream=True, yields incremental text chunks suitable for Gradio streaming.
    When stream=False, returns the full text string.
    """
    if not prompt or not prompt.strip():
        return "Please enter a prompt."

    # Resolve model: prefer UI selection, then env var, else instruct user
    placeholder_token = "LOCAL MODEL OF YOUR CHOICE"
    env_model = os.getenv("OLLAMA_MODEL")
    resolved_model = model or env_model
    if not resolved_model or (isinstance(resolved_model, str) and placeholder_token in resolved_model):
        return (
            "Please select a real local model in the Model dropdown (e.g., 'mistral:latest') "
            "or set OLLAMA_MODEL environment variable."
        )

    # Build an instructive prompt with constraints
    full_prompt = (
        f"Write a clear, helpful response in {language}. "
        f"Aim for ~{word_limit} words. Be concise and well-structured.\n\n"
        f"User prompt:\n{prompt.strip()}"
    )

    # Map approximate word limit to token limit (roughly 1.5 tokens/word)
    approx_num_predict = max(32, int(word_limit * 1.5)) if word_limit else -1

    payload = {
        "model": resolved_model,
        "prompt": full_prompt,
        "stream": stream,
        "options": {
            "temperature": float(temperature),
            "num_predict": approx_num_predict,
        },
    }

    try:
        if stream:
            resp = requests.post(
                OLLAMA_GENERATE_URL,
                json=payload,
                stream=True,
                timeout=60,
            )
            resp.raise_for_status()
            buffer = ""
            for line in resp.iter_lines():
                if not line:
                    continue
                try:
                    data = json.loads(line)
                except json.JSONDecodeError:
                    continue
                piece = data.get("response", "")
                if piece:
                    buffer += piece
                    yield buffer
            # Final yield to ensure Gradio gets the completed text
            if buffer:
                yield buffer
            else:
                yield "No content generated."
        else:
            resp = requests.post(OLLAMA_GENERATE_URL, json=payload, timeout=60)
            if resp.status_code == 200:
                return resp.json().get("response", "No content generated.")
            return f"Error {resp.status_code}: {resp.text}"
    except requests.exceptions.ConnectionError:
        return (
            "Could not connect to Ollama at "
            f"{OLLAMA_HOST}. Is Ollama running? Try: 'ollama run {resolved_model}'."
        )
    except requests.exceptions.Timeout:
        return "Request to the model timed out. Please try again or lower word limit."
    except requests.RequestException as e:
        return f"Request failed: {e}"


# Create modern Gradio UI with Blocks
with gr.Blocks(title="AI-Powered Text Generator") as interface:
    gr.Markdown("""
    # AI-Powered Text Generator
    Enter a prompt, tweak the controls, and generate high-quality text. Works with a local Ollama instance.
    """)

    with gr.Row():
        with gr.Column(scale=3):
            prompt_in = gr.Textbox(
                label="Prompt",
                lines=10,
                placeholder="Describe what you want the AI to write...",
            )
        with gr.Column(scale=2):
            language_in = gr.Dropdown(
                label="Language",
                choices=[
                    "English",
                    "Spanish",
                    "French",
                    "German",
                    "Chinese",
                    "Japanese",
                ],
                value="English",
            )
            word_limit_in = gr.Slider(
                label="Target Word Count",
                minimum=50,
                maximum=1000,
                step=25,
                value=200,
            )
            model_in = gr.Dropdown(
                label="Model (Local via Ollama)",
                choices=[
                    "— LOCAL MODEL OF YOUR CHOICE —",
                    "mistral:latest",
                    "deepseek-r1",
                    "llama3.1",
                    "llama3.2",
                    "qwen2",
                ],
                value="— LOCAL MODEL OF YOUR CHOICE —",
                info=(
                    "Pick a locally installed Ollama model or set OLLAMA_MODEL env var. "
                    "Install with: ollama pull <model>"
                ),
            )
            temperature_in = gr.Slider(
                label="Temperature",
                minimum=0.0,
                maximum=1.5,
                step=0.05,
                value=0.7,
            )
            stream_in = gr.Checkbox(label="Stream Output", value=True)
            generate_btn = gr.Button("Generate", variant="primary")
            clear_btn = gr.Button("Clear")

    output = gr.Markdown(label="Output")

    # Wire up interactions
    generate_btn.click(
        fn=generate_text,
        inputs=[
            prompt_in,
            language_in,
            word_limit_in,
            model_in,
            temperature_in,
            stream_in,
        ],
        outputs=output,
    )

    clear_btn.click(lambda: "", outputs=output)

    gr.Examples(
        examples=[
            "Write a short bio for a software engineer who loves open-source.",
            "Summarize the key points of the benefits of unit testing.",
            "Draft a professional email requesting a project status update.",
        ],
        inputs=prompt_in,
        label="Examples",
    )

# Launch the web app
if __name__ == "__main__":
    interface.queue().launch()
