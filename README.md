# Discover

Follow one or more topics across several platforms in one feed, on live public data.

## Run it

Needs Python 3.10 or newer. No API keys are required.

```
pip install -r requirements.txt uvicorn
uvicorn app:app --port 8000
```

Open http://localhost:8000.

**Optional YouTube results:** create a free YouTube Data API v3 key in Google Cloud and set it as the environment variable `YOUTUBE_API_KEY` before starting. Without it, videos come from PeerTube.

**Tests** (offline, including forced outages): `pip install pytest`, then `python -m pytest`

## Try these

- `latest AI updates`
- `AI, robotics`, then remove one topic
- `cricket`, then choose one platform

## How it is organised

| File | What it does |
|---|---|
| `app.py` | The page and one JSON endpoint |
| `feed.py` | One function per platform, then clean, limit and mix |
| `common.py` | One HTTP helper and one small cache |
| `static/` | Plain HTML, CSS and JavaScript, no build step |

## Data sources

| Source | Content | Limits respected |
|---|---|---|
| YouTube Data API (optional) | Videos | 100 searches a day by default, cached for an hour |
| PeerTube, via Sepia Search | Videos | Cached 10 minutes |
| Mastodon | Posts and images | Public hashtag timelines, cached 10 minutes |
| DEV | Articles | Cached 10 minutes |
| Hacker News | Stories | Cached 10 minutes |

Posts are shown as short excerpts and always link to the original.

Font: [Schibsted Grotesk](https://fonts.google.com/specimen/Schibsted+Grotesk), SIL Open Font License 1.1.
