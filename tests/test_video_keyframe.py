import httpx
import pytest

from agnes_2_5_flash_mcp import agnes_client

BASE_URL = "https://example.invalid/v1"
FRAME = "https://example.invalid/frame.png"


@pytest.mark.parametrize("fields", [
    {"first_frame": FRAME},
    {"last_frame": FRAME},
    {"first_frame": FRAME, "last_frame": FRAME},
])
def test_create_keyframe_omits_aspect_ratio(monkeypatch, fields):
    def post(url, **kwargs):
        assert "aspect_ratio" not in kwargs["json"]
        assert all(kwargs["json"][k] == v for k, v in fields.items())
        return httpx.Response(200, json={"video_id": "vid"},
                              request=httpx.Request("POST", url))

    monkeypatch.setattr(httpx, "post", post)
    assert agnes_client.create_video("test-key", BASE_URL, "test", "keyframe",
                                     aspect_ratio="9:16", **fields)["video_id"] == "vid"


@pytest.mark.parametrize("mode, fields", [
    ("text", {}),
    ("reference", {"images": [FRAME]}),
])
def test_other_video_modes_keep_aspect_ratio(monkeypatch, mode, fields):
    def post(url, **kwargs):
        assert kwargs["json"]["aspect_ratio"] == "9:16"
        return httpx.Response(200, json={"video_id": "vid"},
                              request=httpx.Request("POST", url))

    monkeypatch.setattr(httpx, "post", post)
    agnes_client.create_video("test-key", BASE_URL, "test", mode,
                              aspect_ratio="9:16", **fields)


def test_blocking_keyframe_does_not_claim_requested_ratio(monkeypatch):
    monkeypatch.setattr(agnes_client, "create_video", lambda *a, **kw: {
        "video_id": "vid", "task_id": "task",
    })
    monkeypatch.setattr(agnes_client, "query_video", lambda *a, **kw: {
        "status": "completed", "video_url": "https://example.invalid/result.mp4",
    })
    result = agnes_client.generate_video_blocking("test-key", BASE_URL, "test",
                                                   "keyframe", first_frame=FRAME)
    assert result["aspect_ratio"] is None
