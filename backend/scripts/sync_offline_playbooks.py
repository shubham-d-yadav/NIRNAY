"""Generate frontend/src/data/offlinePlaybooks.json from nirnay_playbooks.json."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "backend" / "app" / "playbooks" / "nirnay_playbooks.json"
DST = ROOT / "frontend" / "src" / "data" / "offlinePlaybooks.json"


def sync() -> None:
    data = json.loads(SRC.read_text(encoding="utf-8"))
    subset = {
        "status": data["status"],
        "reviewed_by": data["reviewed_by"],
        "last_checked": data["last_checked"],
        "unknown_reply": data["unknown_reply"],
        "playbooks": {
            key: data["playbooks"][key]
            for key in ("road_accident", "upi_fraud", "phone_theft")
        },
    }
    DST.parent.mkdir(parents=True, exist_ok=True)
    DST.write_text(json.dumps(subset, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    sync()
