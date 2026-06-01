import json
import os
from models import Item

FILE_PATH = "data.json"


def save_data(items: list) -> bool:
    try:
        raw_list = [obj.to_dict() for obj in items]
        with open(FILE_PATH, "w", encoding="utf-8") as f:
            json.dump(raw_list, f, ensure_ascii=False, indent=4)
        return True
    except IOError:
        return False


def load_data() -> list:
    if not os.path.exists(FILE_PATH):
        return []

    try:
        with open(FILE_PATH, "r", encoding="utf-8") as f:
            raw_list = json.load(f)
        if not isinstance(raw_list, list):
            raise ValueError("Некорректная структура JSON")

        clean_items = []
        for entry in raw_list:
            try:
                clean_items.append(Item.from_dict(entry))
            except (ValueError, TypeError):
                continue
        return clean_items

    except (json.JSONDecodeError, ValueError):
        print(f"[Storage Warning] Файл {FILE_PATH} поврежден. Очистка.")
        return []
