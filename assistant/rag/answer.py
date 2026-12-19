"""Builds the final answer text in the Roboto answer style:

   # emoji Title
   short intro
   ## 🔌 Pin Connection Table     (tables built from the pin map)
   ## 📝 Connection Steps
   ## ⚠️ Critical warning
   ## 💡 Important Notes
   🎥 video line
   🔗 follow-up hints  ("Need code examples? Ask: ...")

The guide text itself already follows this style; this module adds the video line,
the follow-up hints and the clickable suggestions.
"""
from __future__ import annotations

import re

from . import videos as video_lib
from .loader import Board, Chunk, Knowledge
from .templating import render_markdown

FOLLOW_UP_LABELS = {
    "code": "🔗 **Need code examples?** Ask:",
    "troubleshoot": "🔧 **Troubleshooting?** Ask:",
    "wiring": "🔌 **Need wiring help?** Ask:",
    "concept": "📖 **Want to understand it?** Ask:",
    "logic": "🧠 **Want to see the logic?** Ask:",
    "setup": "📝 **Next step?** Ask:",
    "parts": "🧰 **Need the parts?** Ask:",
    "overview": "💬 **Try this:** Ask:",
}

STARTER_IDS = [
    "basics.parts_list",
    "motors.wiring",
    "manual.overview",
    "obstacle.overview",
    "line.overview",
]


def suggestion_for(chunk: Chunk) -> dict:
    return {"label": chunk.title, "query": chunk.ask, "chunk_id": chunk.id}


def starter_suggestions(kb: Knowledge, board: Board) -> list[dict]:
    out = []
    for cid in STARTER_IDS:
        c = kb.chunk_by_id.get(cid)
        if c and c.applies_to(board.id):
            out.append(suggestion_for(c))
    return out


def next_chunks(chunk: Chunk, board: Board, kb: Knowledge) -> list[Chunk]:
    result = []
    for cid in chunk.next:
        c = kb.chunk_by_id.get(cid)
        if c and c.applies_to(board.id) and c.id != chunk.id:
            result.append(c)
    return result


def video_markdown(vids: list[dict]) -> str:
    lines = []
    for v in vids:
        if v["kind"] == "video":
            lines.append(f"🎥 **Watch:** [{v['title']}]({v['url']})")
        else:
            lines.append(f"🎥 **Watch a video:** [Search YouTube — {v['title']}]({v['url']})")
    return "\n".join(lines)


CODE_LABELS = {
    "motor_test": "Motor test",
    "manual_voice": "Phone and voice control",
    "obstacle": "Obstacle avoidance",
    "line_follow": "Line following",
    "ir_test": "IR sensor test",
    "all_in_one": "All four features",
}
_CODE_REF = re.compile(r"\{\{code:(\w+)\}\}")


def downloads_for(chunk: Chunk, board: Board) -> list[dict]:
    """Download buttons for every code file a guide shows."""
    out = []
    for name in dict.fromkeys(_CODE_REF.findall(chunk.body)):
        out.append(
            {
                "name": name,
                "label": CODE_LABELS.get(name, name),
                "filename": f"roboto_{name}_{board.id}.ino",
                "url": f"/api/code/{name}/{board.id}/",
            }
        )
    return out


def kb_answer(chunk: Chunk, board: Board, kb: Knowledge) -> dict:
    """Full answer for one guide."""
    body = render_markdown(chunk.body, board, kb)
    vids = video_lib.suggestions(chunk.video, board, kb) if chunk.video else []
    nexts = next_chunks(chunk, board, kb)

    parts = [body]
    if vids:
        parts.append(video_markdown(vids))
    footer = [f"{FOLLOW_UP_LABELS.get(n.kind, '🔗 **Related:** Ask:')} *\"{n.ask}\"*" for n in nexts[:2]]
    if footer:
        parts.append("\n".join(footer))
    return {
        "text": "\n\n".join(parts),
        "suggestions": [suggestion_for(n) for n in nexts],
        "videos": vids,
        "downloads": downloads_for(chunk, board),
    }


def strip_for_context(markdown: str, limit: int = 700) -> str:
    """Short, code-free text of a guide, used as facts for the helper AI."""
    import re

    text = re.sub(r"```.*?```", "", markdown, flags=re.S)
    text = re.sub(r"[#*`]+", "", text)
    text = re.sub(r"\n{2,}", "\n", text).strip()
    return text[:limit]


def board_facts(board: Board) -> str:
    pins = ", ".join(f"{name}={board.pin_label(name)}" for name in board.pins)
    bt = (
        "Bluetooth is built in (Classic)."
        if board.bluetooth.get("mode") == "builtin"
        else "Bluetooth needs an HC-05 module."
    )
    return f"Board {board.name}. Logic voltage {board.logic_voltage:g}V. {bt} Pins: {pins}."
