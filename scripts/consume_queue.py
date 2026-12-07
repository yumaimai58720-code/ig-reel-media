import json
import os
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import notify_slack
import windsor_client

QUEUE_PATH = Path(__file__).resolve().parent.parent / "docs" / "data" / "post_queue.json"
ACCOUNT_ID = "17841460958965215"


def _is_dry_run() -> bool:
    return os.environ.get("DRY_RUN", "false").lower() == "true"


def pick_next_pending(queue: list[dict]) -> dict | None:
    pending = [entry for entry in queue if entry.get("status") == "pending"]
    if not pending:
        return None
    return min(pending, key=lambda entry: entry.get("order", 0))


def consume(queue: list[dict], account_id: str, dry_run: bool = False) -> tuple[list[dict], str]:
    target = pick_next_pending(queue)
    if target is None:
        return queue, "投稿キューが空です。新しいリールを追加してください"

    try:
        result = windsor_client.post_video(
            account_id,
            target["video_url"],
            target["caption"],
            cover_url=target.get("cover_url"),
            is_ai_generated=target.get("is_ai_generated"),
            dry_run=dry_run,
        )
    except Exception as exc:  # noqa: BLE001 - surfaced verbatim in the Slack message
        return queue, f"⚠️投稿に失敗しました: {exc}"

    if dry_run:
        payload = result.get("payload") if isinstance(result, dict) else None
        print(f"[DRY RUN] would post queue entry {target['id']} ({target['title']}): {payload}")
        return queue, f"🧪[DRY RUN]「{target['title']}」payload: {payload}"

    print(f"posted queue entry {target['id']} ({target['title']}), windsor response: {result}")
    updated_target = {
        **target,
        "status": "posted",
        "posted_at": datetime.now(timezone.utc).isoformat(),
    }
    if isinstance(result, dict) and result.get("media_id"):
        updated_target["media_id"] = result["media_id"]

    new_queue = [
        updated_target if entry["id"] == target["id"] else entry
        for entry in queue
    ]
    return new_queue, f"📤「{target['title']}」を投稿しました"


def _run(account_id: str) -> None:
    if datetime.now(ZoneInfo("Asia/Tokyo")).weekday() >= 5:
        return

    queue = json.loads(QUEUE_PATH.read_text(encoding="utf-8"))
    new_queue, message = consume(queue, account_id, dry_run=_is_dry_run())
    QUEUE_PATH.write_text(json.dumps(new_queue, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    remaining = sum(1 for entry in new_queue if entry.get("status") == "pending")
    if remaining <= 1:
        message += f"\n🎬動画の在庫が残り{remaining}本です。新しいリールを作成してください"

    notify_slack.send(message)


def main() -> None:
    try:
        _run(ACCOUNT_ID)
    except Exception as exc:
        notify_slack.send(f"⚠️自動投稿が異常終了: {exc}")
        raise


if __name__ == "__main__":
    main()
