import os

import requests

API_BASE = "https://connectors.windsor.ai"
TIMEOUT_SECONDS = 30
POST_VIDEO_TIMEOUT_SECONDS = 120


def _api_key() -> str:
    key = os.environ.get("WINDSOR_API_KEY")
    if not key:
        raise RuntimeError("WINDSOR_API_KEY is not set")
    return key


def _raise_without_api_key(response: requests.Response) -> None:
    try:
        response.raise_for_status()
    except requests.HTTPError as exc:
        raise RuntimeError(f"Windsor API error {response.status_code}: {response.text[:200]}") from exc


def get_insights(account_id: str, fields: list[str], date_preset: str = "last_7dT") -> list[dict]:
    response = requests.get(
        f"{API_BASE}/instagram",
        params={
            "api_key": _api_key(),
            "select_accounts": account_id,
            "fields": ",".join(fields),
            "date_preset": date_preset,
        },
        timeout=TIMEOUT_SECONDS,
    )
    _raise_without_api_key(response)
    body = response.json()
    return body["data"] if isinstance(body, dict) else body


def post_video(
    account_id: str,
    video_url: str,
    caption: str,
    cover_url: str | None = None,
    is_ai_generated: bool | None = None,
    dry_run: bool = False,
) -> dict:
    params = {"video_url": video_url, "caption": caption}
    if cover_url is not None:
        params["cover_url"] = cover_url
    if is_ai_generated is not None:
        params["is_ai_generated"] = is_ai_generated

    payload = {"account": account_id, "action": "create_video_post", "params": params}

    if dry_run:
        return {"dry_run": True, "payload": payload}

    response = requests.post(
        f"{API_BASE}/instagram/actions",
        params={"api_key": _api_key()},
        json=payload,
        timeout=POST_VIDEO_TIMEOUT_SECONDS,
    )
    _raise_without_api_key(response)
    return response.json()
