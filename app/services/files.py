from pathlib import Path
import re

def safe_name(text: str) -> str:
    return re.sub(r'[\\/*?:"<>|]', "_", text).strip()

def write_text(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")

def read_json(path: Path):
    import json
    return json.loads(path.read_text(encoding="utf-8"))