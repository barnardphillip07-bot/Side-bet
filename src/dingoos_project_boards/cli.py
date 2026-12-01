from __future__ import annotations

import argparse
import json
import sys
from hashlib import sha256
from pathlib import Path

from .engine import build_board_analytics


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate a DingoOS board export and produce transparent portfolio analytics."
    )
    parser.add_argument("--model", required=True, type=Path, help="Path to board-model-v0.1.json")
    parser.add_argument("--items", required=True, type=Path, help="JSON file containing a work_items array")
    parser.add_argument("--as-of", required=True, help="Snapshot date in YYYY-MM-DD form")
    parser.add_argument("--stale-after-days", type=int, default=14)
    parser.add_argument("--output", type=Path, help="Optional JSON report path; stdout if omitted")
    args = parser.parse_args()

    if args.stale_after_days < 0:
        parser.error("--stale-after-days must be zero or greater")

    model_bytes = args.model.read_bytes()
    items_bytes = args.items.read_bytes()
    model = json.loads(model_bytes)
    payload = json.loads(items_bytes)
    if not isinstance(payload, dict) or not isinstance(payload.get("work_items"), list):
        parser.error("--items file must be a JSON object with a work_items array")

    report = build_board_analytics(
        model=model,
        work_items=payload["work_items"],
        as_of=args.as_of,
        stale_after_days=args.stale_after_days,
    )
    report["source_manifest"] = {
        "source_type": payload.get("source_type", "UNSPECIFIED"),
        "live_export": payload.get("live_export", False),
        "source_locator": payload.get("source_locator"),
        "work_items_sha256": sha256(items_bytes).hexdigest(),
        "board_model_sha256": sha256(model_bytes).hexdigest(),
        "work_items_count": len(payload["work_items"]),
    }
    report_text = json.dumps(report, indent=2, sort_keys=True) + "\\n"

    if args.output:
        args.output.write_text(report_text, encoding="utf-8")
    else:
        sys.stdout.write(report_text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
