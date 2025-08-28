# memory_store.py
# Simple in-memory conversation memory per user_id.
# For production you should replace with a persistent DB.

from typing import Dict, List, Any
import threading
import time

_lock = threading.Lock()

# Structure: { user_id: [ {role: 'user'|'assistant'|'system', 'text': "...", 'ts': timestamp}, ... ] }
_MEMORY: Dict[str, List[Dict[str, Any]]] = {}

def append_message(user_id: str, role: str, text: str):
    with _lock:
        _MEMORY.setdefault(user_id, []).append({
            "role": role,
            "text": text,
            "ts": time.time()
        })

def get_history(user_id: str, limit: int = 50) -> List[Dict[str, Any]]:
    with _lock:
        return _MEMORY.get(user_id, [])[-limit:]

def clear_history(user_id: str):
    with _lock:
        _MEMORY.pop(user_id, None)

def export_history(user_id: str) -> List[Dict[str, Any]]:
    # same as get_history for now
    return get_history(user_id, limit=1000)
