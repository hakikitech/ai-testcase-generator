import json
import os
import requests


OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/chat")


def generate_with_ollama(prompt: str, model: str = "llama3.2", ollama_url: str = None) -> str:
    url = ollama_url or OLLAMA_URL
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": "You generate valid JSON test cases only."},
            {"role": "user", "content": prompt},
        ],
        "stream": False,
        "format": "json",
        "options": {
            "temperature": 0.2
        }
    }

    response = requests.post(url, json=payload, timeout=120)
    response.raise_for_status()

    data = response.json()
    # Ollama returns message.content
    if isinstance(data, dict) and "message" in data and "content" in data["message"]:
        return data["message"]["content"]
    return json.dumps(data)


def generate_with_openai(prompt: str, model: str, api_key: str) -> str:
    if not api_key:
        raise ValueError("OpenAI API key is required for provider OpenAI")

    url = "https://api.openai.com/v1/chat/completions"
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": "You generate valid JSON test cases only."},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.2,
        "n": 1,
    }

    resp = requests.post(url, json=payload, headers=headers, timeout=120)
    resp.raise_for_status()
    data = resp.json()
    # standard OpenAI response
    return data["choices"][0]["message"]["content"]


def generate_with_gemini(prompt: str, model: str, api_key: str) -> str:
    if not api_key:
        raise ValueError("Gemini API key is required for provider Gemini")

    # Try Google Generative API endpoint with API key query param
    url = f"https://generativelanguage.googleapis.com/v1beta2/models/{model}:generate?key={api_key}"
    payload = {
        "prompt": {"text": prompt},
        "temperature": 0.2,
        "maxOutputTokens": 1024,
    }

    resp = requests.post(url, json=payload, timeout=120)
    resp.raise_for_status()
    data = resp.json()

    # robust extraction of generated text from possible response shapes
    if isinstance(data, dict):
        candidates = data.get("candidates") or []
        if candidates:
            cand = candidates[0]
            if isinstance(cand, dict):
                for key in ("content", "output", "text", "candidate"):
                    if key in cand:
                        val = cand[key]
                        if isinstance(val, str):
                            return val
                        if isinstance(val, list) and val:
                            if isinstance(val[0], str):
                                return val[0]
                            if isinstance(val[0], dict) and "content" in val[0]:
                                return val[0]["content"]
        # fallback: some responses include 'output' at top level
        if "output" in data and isinstance(data["output"], str):
            return data["output"]

    return json.dumps(data)


def generate_test_cases(
    prompt: str,
    provider: str = "Ollama",
    model: str = "llama3.2",
    api_key: str = None,
    ollama_url: str = None,
) -> str:
    provider = (provider or "").strip()
    if provider.lower() == "ollama":
        return generate_with_ollama(prompt, model=model, ollama_url=ollama_url)
    if provider.lower() == "openai":
        return generate_with_openai(prompt, model=model, api_key=api_key)
    if provider.lower() == "gemini":
        return generate_with_gemini(prompt, model=model, api_key=api_key)

    raise ValueError(f"Unsupported provider: {provider}")