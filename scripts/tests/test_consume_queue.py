import pytest

from consume_queue import _is_dry_run, consume, main, pick_next_pending


def test_pick_next_pending_returns_lowest_order():
    queue = [
        {"id": "a", "order": 2, "status": "pending"},
        {"id": "b", "order": 1, "status": "pending"},
        {"id": "c", "order": 0, "status": "posted"},
    ]
    assert pick_next_pending(queue)["id"] == "b"


def test_pick_next_pending_returns_none_when_empty():
    assert pick_next_pending([{"id": "a", "order": 1, "status": "posted"}]) is None


def test_pick_next_pending_ignores_entries_missing_status_or_order():
    queue = [{"id": "a"}, {"id": "b", "status": "pending", "order": 1}]
    assert pick_next_pending(queue)["id"] == "b"


def test_consume_marks_posted_on_success(mocker):
    queue = [{"id": "a", "order": 1, "status": "pending", "video_url": "u", "caption": "c", "title": "t"}]
    mocker.patch("consume_queue.windsor_client.post_video", return_value={"media_id": "999"})
    new_queue, message = consume(queue, "17841460958965215")
    assert new_queue[0]["status"] == "posted"
    assert new_queue[0]["media_id"] == "999"
    assert "posted_at" in new_queue[0]
    assert "t" in message


def test_consume_dry_run_does_not_mark_posted_and_labels_message(mocker):
    queue = [{"id": "a", "order": 1, "status": "pending", "video_url": "u", "caption": "c", "title": "t"}]
    mocker.patch(
        "consume_queue.windsor_client.post_video",
        return_value={"dry_run": True, "payload": {"action": "create_video_post"}},
    )
    new_queue, message = consume(queue, "17841460958965215", dry_run=True)
    assert new_queue == queue
    assert "DRY RUN" in message
    assert "t" in message


def test_consume_keeps_pending_on_failure(mocker):
    queue = [{"id": "a", "order": 1, "status": "pending", "video_url": "u", "caption": "c", "title": "t"}]
    mocker.patch("consume_queue.windsor_client.post_video", side_effect=RuntimeError("boom"))
    new_queue, message = consume(queue, "17841460958965215")
    assert new_queue[0]["status"] == "pending"
    assert "boom" in message


def test_consume_reports_empty_queue():
    new_queue, message = consume([], "17841460958965215")
    assert new_queue == []
    assert "空" in message


def test_is_dry_run_reads_true_from_env(monkeypatch):
    monkeypatch.setenv("DRY_RUN", "true")
    assert _is_dry_run() is True


def test_is_dry_run_defaults_false_when_unset(monkeypatch):
    monkeypatch.delenv("DRY_RUN", raising=False)
    assert _is_dry_run() is False


def test_consume_passes_cover_url_and_ai_flag(mocker):
    queue = [{"id": "a", "order": 1, "status": "pending", "video_url": "u", "caption": "c",
              "title": "t", "cover_url": "cu", "is_ai_generated": True}]
    spy = mocker.patch("consume_queue.windsor_client.post_video", return_value={"ok": True})
    consume(queue, "17841460958965215")
    spy.assert_called_once_with("17841460958965215", "u", "c", cover_url="cu", is_ai_generated=True, dry_run=False)


def test_main_notifies_slack_and_reraises_on_unexpected_error(mocker):
    mocker.patch("consume_queue._run", side_effect=RuntimeError("boom"))
    spy = mocker.patch("consume_queue.notify_slack.send")
    with pytest.raises(RuntimeError):
        main()
    spy.assert_called_once()
    assert "boom" in spy.call_args[0][0]
