from fetch_snapshot import merge_snapshots


def test_merge_snapshots_upserts_by_id():
    existing = [{"id": "1_2026-12-06", "media_views": 10}]
    insights = [{"media_id": "1", "media_views": 20, "timestamp": "2026-12-05T00:00:00+0000"}]
    result = merge_snapshots(existing, insights, today="2026-12-07")
    ids = [r["id"] for r in result]
    assert "1_2026-12-06" in ids and "1_2026-12-07" in ids
    added = next(r for r in result if r["id"] == "1_2026-12-07")
    assert added["media_views"] == 20
    assert added["date"] == "2026-12-07"


def test_merge_snapshots_replaces_existing_entry_for_same_day():
    existing = [{"id": "1_2026-12-07", "media_views": 10}]
    insights = [{"media_id": "1", "media_views": 99, "timestamp": "2026-12-05T00:00:00+0000"}]
    result = merge_snapshots(existing, insights, today="2026-12-07")
    assert len(result) == 1
    assert result[0]["media_views"] == 99
