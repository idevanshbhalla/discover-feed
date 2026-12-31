"""Offline tests: rules, and what happens when sources fail. Run: python -m pytest"""
import asyncio
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).parent.parent))
import app as web
import common
import feed

@pytest.fixture(autouse=True)
def fresh(monkeypatch):
    for cache in (feed.cache, feed.youtube_cache):
        cache.items.clear()
    monkeypatch.delenv("YOUTUBE_API_KEY", raising=False)


def fake(replies):
    """Stand-in for fetch_json. A SourceError in the table is raised, anything else is returned."""
    async def fetch(url, *, name, **kwargs):
        reply = replies.get(name, common.SourceError(f"{name} is down"))
        if isinstance(reply, Exception):
            raise reply
        return reply
    return fetch


def test_topics():
    assert feed.topics("latest AI updates") == ["ai"]
    assert feed.topics("AI, robotics #climate") == ["ai", "robotics", "climate"]
    assert feed.topics("#ai #ai") == ["ai"]
    assert feed.topics(" , ") == []


def test_mentions_needs_whole_words():
    assert feed.mentions("ai", "New AI tools") and not feed.mentions("ai", "Airline review")


def test_tidy_drops_old_repeated_and_excess_posts():
    now = datetime.now(timezone.utc)
    def p(n, creator="a", days=0, title=None):
        return feed.post("X", "post", f"https://x/{n}", creator, (now - timedelta(days=days, minutes=n)).isoformat(), title or f"t{n}")
    posts = [p(1), p(2), p(3), p(4), p(5, "b", days=40), p(6, "c", title="same"), p(7, "d", title="Same!")]
    assert [x["url"][-1] for x in feed.tidy(posts, now - timedelta(days=30), now)] == ["1", "2", "3", "6"]


def test_mix_takes_turns():
    assert feed.mix([[1, 2, 3], [], ["a"]]) == [1, "a", 2, 3]


def test_feed_survives_failed_sources(monkeypatch):
    now = datetime.now(timezone.utc).isoformat()
    monkeypatch.setattr(feed, "fetch_json", fake({
        "Hacker News": {"hits": [{"objectID": "1", "author": "x", "created_at": now, "title": "Hello AI"}]},
        "DEV": [{"unexpected": True}]}))
    result = asyncio.run(feed.build(["ai"], 7))
    states = {s["platform"]: s["state"] for s in result["sources"]}
    assert len(result["posts"]) == 1
    assert states == {"YouTube": "off", "PeerTube": "failed", "Mastodon": "failed", "DEV": "failed", "Hacker News": "ok"}


def test_youtube_key_is_never_exposed(monkeypatch):
    monkeypatch.setenv("YOUTUBE_API_KEY", "secret-key")
    monkeypatch.setattr(feed, "fetch_json", fake({"YouTube": common.SourceError("YouTube refused the request (access or daily quota)")}))
    assert "secret-key" not in str(asyncio.run(feed.build(["ai"], 7)))


def test_api_rejects_empty_topics():
    reply = TestClient(web.app).get("/api/feed?topics=,")
    assert (reply.status_code, reply.json()["error"]) == (422, "no_topic")
