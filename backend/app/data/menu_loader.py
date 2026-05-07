import json
from functools import lru_cache
from pathlib import Path

from pydantic import TypeAdapter

from app.models.types import Drink

_MENU_PATH = Path(__file__).resolve().parent / "menu.json"


@lru_cache
def load_menu() -> list[Drink]:
    if not _MENU_PATH.exists():
        raise RuntimeError(f"Menu file not found: {_MENU_PATH}")

    data = json.loads(_MENU_PATH.read_text(encoding="utf-8"))
    adapter = TypeAdapter(list[Drink])
    return adapter.validate_python(data)
