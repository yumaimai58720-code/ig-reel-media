import json
import os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import windsor_client

QUEUE_PATH = Path(__file__).resolve().parent.parent / "docs" / "data" / "post_queue.json"


def _is_dry_run() -> bool:
    return os.environ.get("DRY_RUN", "false").lower() == "true"


def pick_next_pending(queue: list[dict]) -> dict | None:
    pending = [entry for entry in queue if entry["status"] == "pending"]
    if not pending:
        return None
    return min(pending, key=lambda entry: entry["order"])


def consume(queue: list[dict], account_id: str, dry_run: bool = False) -> tuple[list[dict], str]:
    target = pick_next_pending(queue)
    if target is None:
        return queue, "投稿キューが空です。新しいリールを追加してください"

    try:
        windsor_client.post_video(
            account_id,
            target["video_url"],
            target["caption"],
            cover_url=target.get("cover_url"),
            is_ai_generated=target.get("is_ai_generated"),
            dry_run=dry_run,
        )
    except Exception as exc:  # noqa: BLE001 - surfaced verbatim in the Slack message
        return queue, f"⚠️投稿に失敗しました: {exc}"

    new_queue = [
        {**entry, "status": "posted"} if entry["id"] == target["id"] else entry
        for entry in queue
    ]
    return new_queue, f"📤「{target['title']}」を投稿しました"


def main() -> None:
    if datetime.now(ZoneInfo("Asia/Tokyo")).weekday() >= 5:
        return

    queue = json.loads(QUEUE_PATH.read_text(encoding="utf-8"))
    account_id = "17841460958965215"
    new_queue, message = consume(queue, account_id, dry_run=_is_dry_run())
    QUEUE_PATH.write_text(json.dumps(new_queue, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    remaining = sum(1 for entry in new_queue if entry["status"] == "pending")
    if remaining <= 1:
        message += f"\n🎬動画の在庫が残り{remaining}本です。新しいリールを作成してください"

    import notify_slack

    notify_slack.send(message)


if __name__ == "__main__":
    main()
