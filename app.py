"""Web server: one page and one JSON endpoint."""
from pathlib import Path

from fastapi import FastAPI, Query, Response
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

import feed
from common import SourceError

STATIC = Path(__file__).parent / "static"
app = FastAPI(title="Discover")


def problem(status, code, message):
    return JSONResponse({"error": code, "message": message}, status, headers={"Cache-Control": "no-store"})


@app.exception_handler(SourceError)
async def source_failed(request, error):
    return problem(503, "source_down", str(error))


@app.get("/api/feed")
async def api_feed(response: Response, topics: str = Query(min_length=1, max_length=200),
                   days: int = Query(30, ge=1, le=90)):
    terms = feed.topics(topics)
    if not terms:
        return problem(422, "no_topic", "Enter at least one topic, such as “AI” or “#robotics”.")
    result = await feed.build(terms, days)
    healthy = all(s["state"] in ("ok", "off") for s in result["sources"])
    response.headers["Cache-Control"] = "public, s-maxage=300" if healthy else "no-store"
    return result


@app.get("/")
async def home():
    return FileResponse(STATIC / "index.html")


app.mount("/static", StaticFiles(directory=STATIC), name="static")
