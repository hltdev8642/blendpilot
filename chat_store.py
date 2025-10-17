import json
import os
from pathlib import Path

# Chat message store
HISTORY_FILE = Path(__file__).parent / "chat_history.json"

def load_history():
    if HISTORY_FILE.exists():
        with open(HISTORY_FILE, 'r') as f:
            return json.load(f)
    return []

def save_history(history):
    with open(HISTORY_FILE, 'w') as f:
        json.dump(history, f, indent=2)

def add_message(prompt, response):
    history = load_history()
    history.append({"prompt": prompt, "response": response})
    save_history(history)

def get_history():
    return load_history()

def search_history(query):
    history = load_history()
    return [msg for msg in history if query.lower() in msg['prompt'].lower() or query.lower() in str(msg['response']).lower()]

def export_history(filepath):
    history = load_history()
    with open(filepath, 'w') as f:
        json.dump(history, f, indent=2)

def import_history(filepath):
    with open(filepath, 'r') as f:
        history = json.load(f)
    save_history(history)