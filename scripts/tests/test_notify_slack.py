import os

from notify_slack import send


def test_send_posts_text_payload(requests_mock):
    m = requests_mock.post("https://hooks.slack.com/services/TEST/TEST/TEST", json={})
    os.environ["SLACK_WEBHOOK_URL"] = "https://hooks.slack.com/services/TEST/TEST/TEST"
    send("hello")
    assert m.last_request.json() == {"text": "hello"}
