from typing import Dict, Any
import os
from config import OPENAI_API_KEY, OPENAI_MODEL, ENABLE_GPT_FOR_CANDIDATES_ONLY
import json
import requests

def refine_with_gpt(candidate: Dict[str, Any]) -> Dict[str, Any]:
    """
    Send compact prompt with only essential fields to control cost.
    Returns dict with entry, sl, targets and rationale from GPT.
    """
    if not OPENAI_API_KEY:
        candidate["gpt"] = {"note": "OPENAI_API_KEY missing; skipping GPT refinement."}
        return candidate

    prompt = f"""You are a trading assistant. Given this signal, return JSON with keys: entry, sl, targets (list), confidence_adjust, notes.
Signal:
{json.dumps(candidate, ensure_ascii=False)}
Rules:
- Entry near recent close with small buffer.
- SL beyond recent swing.
- 2 targets: T1 conservative, T2 stretch.
- confidence_adjust in [-0.1, +0.1] based on coherence.
Return only JSON.
"""
    try:
        # Using OpenAI Chat Completions format (replace with your SDK if needed)
        url = "https://api.openai.com/v1/chat/completions"
        headers = {"Authorization": f"Bearer {OPENAI_API_KEY}", "Content-Type": "application/json"}
        body = {
            "model": OPENAI_MODEL,
            "messages": [
                {"role": "system", "content": "You are a precise trading model that outputs strict JSON."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.2,
            "response_format": {"type": "json_object"}
        }
        r = requests.post(url, headers=headers, json=body, timeout=60)
        r.raise_for_status()
        text = r.json()["choices"][0]["message"]["content"]
        data = json.loads(text)
        candidate["gpt"] = data
        # adjust confidence if provided
        adj = float(data.get("confidence_adjust", 0.0) or 0.0)
        candidate["confidence"] = float(min(0.99, max(0.0, candidate["confidence"] + adj)))
        return candidate
    except Exception as e:
        candidate["gpt"] = {"error": str(e)[:200]}
        return candidate
