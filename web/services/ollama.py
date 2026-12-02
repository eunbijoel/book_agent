from __future__ import annotations

import json
import urllib.request

OLLAMA_BASE = "http://localhost:11434"
DEFAULT_MODEL = "gemma4:31b"


def list_models(base_url: str = OLLAMA_BASE) -> list[dict]:
    req = urllib.request.Request(f"{base_url}/api/tags")
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read().decode())
    return data.get("models", [])


def model_names(base_url: str = OLLAMA_BASE, preferred: str = DEFAULT_MODEL) -> list[str]:
    """Return installed model names with preferred default first when present."""
    names = [m["name"] for m in list_models(base_url)]
    if preferred in names:
        return [preferred] + [n for n in names if n != preferred]
    return names


def is_running(base_url: str = OLLAMA_BASE) -> bool:
    try:
        list_models(base_url)
        return True
    except Exception:
        return False
