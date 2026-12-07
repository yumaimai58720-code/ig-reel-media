import os

import requests

TIMEOUT_SECONDS = 15


def send(text: str) -> None:
    webhook_url = os.environ["SLACK_WEBHOOK_URL"]
    response = requests.post(webhook_url, json={"text": text}, timeout=TIMEOUT_SECONDS)
    response.raise_for_status()
