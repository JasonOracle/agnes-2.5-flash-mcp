import httpx
import pytest

from agnes_2_5_flash_mcp import agnes_client

BASE_URL = "https://example.invalid/v1"
VIDEO_URL = "https://example.invalid/result.mp4"


@pytest.mark.parametrize("fields, expected", [
    ({"url": VIDEO_URL}, VIDEO_URL),
    ({"metadata": {"url": VIDEO_URL}}, VIDEO_URL),
    ({"url": VIDEO_URL, "metadata": {"url": "https://example.invalid/old.mp4"}}, VIDEO_URL),
    ({"url": None, "metadata": {"url": VIDEO_URL}}, VIDEO_URL),
    ({}, None),
])
def test_query_video_url(monkeypatch, fields, expected):
    request = httpx.Request("GET", "https://example.invalid/agnesapi")
    monkeypatch.setattr(httpx, "get", lambda *a, **kw: httpx.Response(
        200, json={"status": "completed", **fields}, request=request
    ))
    assert agnes_client.query_video("test-key", BASE_URL, "id")["video_url"] == expected


def test_blocking_video_returns_documented_url(monkeypatch):
    monkeypatch.setattr(agnes_client, "create_video", lambda *a, **kw: {
        "video_id": "id", "task_id": "task"
    })
    request = httpx.Request("GET", "https://example.invalid/agnesapi")
    monkeypatch.setattr(httpx, "get", lambda *a, **kw: httpx.Response(
        200, json={"status": "completed", "url": VIDEO_URL}, request=request
    ))
    result = agnes_client.generate_video_blocking("test-key", BASE_URL, "test", "text")
    assert result["video_url"] == VIDEO_URL
