import json
from pathlib import Path
from typing import Any


RECORDS_PATH = Path("records.json")


def load_records() -> list[dict[str, Any]]:
    if not RECORDS_PATH.exists():
        return []
    try:
        data = json.loads(RECORDS_PATH.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        print(f"[records] failed to read records.json: {exc}")
        return []
    if not isinstance(data, list):
        return []
    return [item for item in data if isinstance(item, dict)]


def save_records(records: list[dict[str, Any]]) -> None:
    try:
        RECORDS_PATH.write_text(
            json.dumps(records, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    except OSError as exc:
        print(f"[records] failed to save records.json: {exc}")


def add_record(
    records: list[dict[str, Any]],
    name: str,
    time_ms: int,
    score: int,
    difficulty: str,
) -> list[dict[str, Any]]:
    clean_name = (name or "Unknown").strip()[:24] or "Unknown"
    new_record = {
        "name": clean_name,
        "time_ms": int(time_ms),
        "score": int(score),
        "difficulty": difficulty,
    }
    merged = [new_record, *records]
    # Я сортирую по времени, а при равенстве по большему счету.
    merged.sort(key=lambda item: (item.get("time_ms", 10**12), -item.get("score", 0)))
    return merged[:50]

