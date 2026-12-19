"""YouTube suggestions from OUR curated list. Never invents a video link."""
from __future__ import annotations

from urllib.parse import quote_plus

from .loader import Board, Knowledge


def _fill(text: str, board: Board) -> str:
    return text.replace("{board_short}", board.short).replace("{board}", board.name)


def suggestions(topic_id: str, board: Board, kb: Knowledge, limit: int = 2) -> list[dict]:
    """Returns [{'title','url','kind'}]. kind is 'video' (checked by you) or 'search'."""
    topic = kb.videos.get(topic_id)
    if not topic:
        return []
    verified = []
    for v in topic.get("videos", []):
        boards = v.get("boards", "all")
        if boards == "all" or board.id in boards:
            verified.append({"title": v["title"], "url": v["url"], "kind": "video"})
    if verified:
        return verified[:limit]
    query = _fill(topic["search"], board)
    return [
        {
            "title": _fill(topic["title"], board),
            "url": "https://www.youtube.com/results?search_query=" + quote_plus(query),
            "kind": "search",
        }
    ]
