import json
import os
import requests


OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/chat")


def generate_with_ollama(prompt: str, model: str = "llama3.2") -> str:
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

    response = requests.post(OLLAMA_URL, json=payload, timeout=120)
    response.raise_for_status()

    data = response.json()
    return data["message"]["content"]


def generate_test_cases(prompt: str, provider: str = "Ollama", model: str = "llama3.2") -> str:
    if provider == "Ollama":
        return generate_with_ollama(prompt, model=model)

    raise ValueError(f"Unsupported provider: {provider}")