import json
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import windsor_client

ACCOUNT_ID = "17841460958965215"
FIELDS = [
    "media_id",
    "timestamp",
    "media_type",
    "media_caption",
    "media_permalink",
    "media_reach",
    "media_views",
    "media_like_count",
    "media_total_comments_count",
    "media_saved",
    "media_shares",
]
SNAPSHOTS_PATH = Path(__file__).resolve().parent.parent / "docs" / "data" / "post_snapshots.json"


def merge_snapshots(existing: list[dict], insights: list[dict], today: str) -> list[dict]:
    by_id = {entry["id"]: entry for entry in existing}
    snapshot_at = datetime.now(timezone.utc).isoformat()
    for insight in insights:
        entry = dict(insight)
        entry["id"] = f"{insight['media_id']}_{today}"
        entry["date"] = today
        entry["snapshot_at"] = snapshot_at
        by_id[entry["id"]] = entry
    return list(by_id.values())


def main() -> None:
    today = datetime.now(ZoneInfo("Asia/Tokyo")).strftime("%Y-%m-%d")
    insights = windsor_client.get_insights(ACCOUNT_ID, FIELDS)
    existing = json.loads(SNAPSHOTS_PATH.read_text(encoding="utf-8"))
    merged = merge_snapshots(existing, insights, today)
    SNAPSHOTS_PATH.write_text(
        json.dumps(merged, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
