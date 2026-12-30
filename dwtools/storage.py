"""Todo list + notes, persisted as JSON.

Data lives in $DW_DATA_DIR, or ~/.darkest_world/ by default,
so it survives between runs in Termux and on desktop alike.
"""
import json
import os
import time


def data_dir() -> str:
    path = os.environ.get("DW_DATA_DIR") or os.path.join(os.path.expanduser("~"), ".darkest_world")
    os.makedirs(path, exist_ok=True)
    return path


def _path(name: str) -> str:
    return os.path.join(data_dir(), name)


def _load(name: str) -> list:
    try:
        with open(_path(name), encoding="utf-8") as fh:
            data = json.load(fh)
            return data if isinstance(data, list) else []
    except (OSError, json.JSONDecodeError):
        return []


def _save(name: str, items: list) -> None:
    with open(_path(name), "w", encoding="utf-8") as fh:
        json.dump(items, fh, ensure_ascii=False, indent=2)


# ------------------------------------------------------------------ todos
def todo_add(text: str) -> dict:
    items = _load("todos.json")
    item = {"id": (max((i["id"] for i in items), default=0) + 1),
            "text": text, "done": False,
            "created": time.strftime("%Y-%m-%d %H:%M")}
    items.append(item)
    _save("todos.json", items)
    return item


def todo_list() -> list:
    return _load("todos.json")


def todo_done(item_id: int) -> bool:
    items = _load("todos.json")
    for item in items:
        if item["id"] == item_id:
            item["done"] = True
            _save("todos.json", items)
            return True
    return False


def todo_remove(item_id: int) -> bool:
    items = _load("todos.json")
    kept = [i for i in items if i["id"] != item_id]
    if len(kept) == len(items):
        return False
    _save("todos.json", kept)
    return True


def todo_clear_done() -> int:
    items = _load("todos.json")
    kept = [i for i in items if not i["done"]]
    _save("todos.json", kept)
    return len(items) - len(kept)


# ------------------------------------------------------------------ notes
def note_add(title: str, body: str = "") -> dict:
    items = _load("notes.json")
    item = {"id": (max((i["id"] for i in items), default=0) + 1),
            "title": title, "body": body,
            "created": time.strftime("%Y-%m-%d %H:%M")}
    items.append(item)
    _save("notes.json", items)
    return item


def note_list() -> list:
    return _load("notes.json")


def note_get(item_id: int):
    for item in _load("notes.json"):
        if item["id"] == item_id:
            return item
    return None


def note_remove(item_id: int) -> bool:
    items = _load("notes.json")
    kept = [i for i in items if i["id"] != item_id]
    if len(kept) == len(items):
        return False
    _save("notes.json", kept)
    return True


def note_search(query: str) -> list:
    query = query.lower()
    return [i for i in _load("notes.json")
            if query in i["title"].lower() or query in i["body"].lower()]
