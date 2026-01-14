
# -*- coding: utf-8 -*-
import json
import os
from typing import Dict, Any

MEM_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'memoria.json')

def _load() -> Dict[str, Any]:
    if not os.path.exists(MEM_PATH):
        return {"users": {}}
    with open(MEM_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)

def _save(data: Dict[str, Any]):
    os.makedirs(os.path.dirname(MEM_PATH), exist_ok=True)
    with open(MEM_PATH, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def save_memory(user_id: str, key: str, value: Any) -> Dict[str, Any]:
    data = _load()
    users = data.setdefault('users', {})
    user = users.setdefault(user_id, {})
    user[key] = value
    _save(data)
    return user

def get_memory(user_id: str) -> Dict[str, Any]:
    data = _load()
    return data.get('users', {}).get(user_id, {})
