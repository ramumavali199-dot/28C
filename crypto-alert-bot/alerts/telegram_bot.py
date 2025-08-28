import requests
from typing import Dict, Any
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID

def send_alert(msg: str) -> bool:
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        return False
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        data = {"chat_id": TELEGRAM_CHAT_ID, "text": msg, "parse_mode": "Markdown"}
        r = requests.post(url, data=data, timeout=20)
        return r.status_code == 200
    except Exception:
        return False

def format_signal_message(sig: Dict[str, Any]) -> str:
    g = sig.get("gpt", {})
    t1, t2 = None, None
    targets = g.get("targets") if isinstance(g, dict) else None
    if isinstance(targets, list) and len(targets) >= 2:
        t1, t2 = targets[0], targets[1]
    sl = g.get("sl")
    entry = g.get("entry")

    parts = [
        f"*{sig['symbol']}* — *{sig['direction']}*",
        f"Confidence: `{sig['confidence']:.2f}`",
        f"Reason: {sig['reason']}",
    ]
    if entry: parts.append(f"Entry: `{entry}`")
    if sl: parts.append(f"SL: `{sl}`")
    if t1 is not None: parts.append(f"T1: `{t1}`")
    if t2 is not None: parts.append(f"T2: `{t2}`")
    if 'T3' in g: parts.append(f"T3: `{g.get('T3')}`")
    # include pre_targets (ATR-based) if GPT didn't override targets
    if 'pre_targets' in sig and isinstance(sig['pre_targets'], dict):
        pt = sig['pre_targets']
        if pt.get('T1') is not None:
            parts.append(f"PreTargets (ATR): T1 `{pt['T1']}`, T2 `{pt['T2']}`, T3 `{pt['T3']}`")
        if pt.get('SL') is not None and not sl:
            parts.append(f"PreSL (ATR): `{pt['SL']}`")
    if 'option_rationale' in sig: parts.append(f"Options: {sig['option_rationale']}")
    if 'sentiment' in sig: parts.append(f"News Sentiment: `{sig['sentiment']:+.2f}`")
    return "\n".join(parts)
