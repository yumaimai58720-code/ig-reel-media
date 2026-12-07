from windsor_client import get_insights, post_video


def test_get_insights_returns_list(requests_mock):
    requests_mock.get(
        "https://connectors.windsor.ai/instagram",
        json={"data": [{"media_id": "1", "media_views": 10}]},
    )
    result = get_insights("17841460958965215", ["media_id", "media_views"])
    assert result == [{"media_id": "1", "media_views": 10}]


def test_post_video_dry_run_does_not_call_api(requests_mock):
    m = requests_mock.post("https://connectors.windsor.ai/instagram/actions", json={})
    result = post_video("17841460958965215", "https://x/video.mp4", "caption", dry_run=True)
    assert result["dry_run"] is True
    assert m.call_count == 0


def test_post_video_includes_cover_url_and_ai_flag(requests_mock):
    m = requests_mock.post("https://connectors.windsor.ai/instagram/actions", json={"ok": True})
    post_video(
        "17841460958965215",
        "https://x/video.mp4",
        "caption",
        cover_url="https://x/cover.jpg",
        is_ai_generated=True,
    )
    sent = m.last_request.json()
    assert sent["account"] == "17841460958965215"
    assert sent["action"] == "create_video_post"
    assert sent["params"]["cover_url"] == "https://x/cover.jpg"
    assert sent["params"]["is_ai_generated"] is True


def test_post_video_omits_cover_url_and_ai_flag_when_not_given(requests_mock):
    m = requests_mock.post("https://connectors.windsor.ai/instagram/actions", json={"ok": True})
    post_video("17841460958965215", "https://x/video.mp4", "caption")
    sent = m.last_request.json()
    assert "cover_url" not in sent["params"]
    assert "is_ai_generated" not in sent["params"]
