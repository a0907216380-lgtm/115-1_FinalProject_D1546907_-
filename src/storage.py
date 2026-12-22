from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def flatten_payload(data: Any, prefix: str = "", depth: int = 0, max_depth: int = 8) -> dict[str, Any]:
    """Recursively flatten nested JSON/dict payloads with explicit base cases."""
    if depth >= max_depth:
        return {prefix or "value": str(data)}
    if isinstance(data, dict):
        result: dict[str, Any] = {}
        for key, value in data.items():
            next_key = f"{prefix}.{key}" if prefix else str(key)
            result.update(flatten_payload(value, next_key, depth + 1, max_depth))
        return result
    if isinstance(data, list):
        return {prefix or "items": json.dumps(data, ensure_ascii=False)}
    return {prefix or "value": data}


def save_telemetry_record(record: dict[str, Any], data_dir: Path) -> dict[str, Any]:
    """Persist latest JSON snapshot and append history CSV using context managers."""
    data_dir.mkdir(parents=True, exist_ok=True)
    latest_path = data_dir / "latest.json"
    history_path = data_dir / "history.csv"

    payload = {"timestamp": datetime.now(timezone.utc).isoformat(), **record}
    try:
        with latest_path.open("w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)

        fieldnames = ["timestamp", "temperature_c", "humidity_rh", "mold_risk", "alert"]
        file_exists = history_path.exists()
        with history_path.open("a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            if not file_exists:
                writer.writeheader()
            writer.writerow({k: payload.get(k, "") for k in fieldnames})
    except OSError as exc:
        return {"ok": False, "error": str(exc)}
    return {"ok": True, "latest": str(latest_path), "history": str(history_path)}
