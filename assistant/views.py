"""HTTP layer. Thin on purpose: all thinking happens in assistant/rag/."""
from __future__ import annotations

import json
import logging

from django.conf import settings
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_POST

from .models import Conversation, Message
from .rag.loader import KnowledgeError
from .rag.pipeline import get_assistant
from .rag.templating import render_code

log = logging.getLogger("assistant")

SESSION_CTX_KEY = "roboto_ctx"


def _json_body(request) -> dict | None:
    try:
        data = json.loads(request.body.decode("utf-8") or "{}")
    except (ValueError, UnicodeDecodeError):
        return None
    return data if isinstance(data, dict) else None


def _board_summary(board) -> dict:
    return {
        "id": board.id,
        "name": board.name,
        "short": board.short,
        "family": board.family,
        "logic_voltage": board.logic_voltage,
        "bluetooth_builtin": board.bluetooth.get("mode") == "builtin",
        "pins": {name: board.pin_label(name) for name in board.pins},
    }


def _conversation(request, board_id: str) -> Conversation:
    if not request.session.session_key:
        request.session.save()
    conv_id = request.session.get("roboto_conversation")
    conv = Conversation.objects.filter(pk=conv_id).first() if conv_id else None
    if conv is None:
        conv = Conversation.objects.create(session_key=request.session.session_key, board=board_id)
        request.session["roboto_conversation"] = conv.pk
    return conv


# Sidebar topics: (guide id, icon). The words come from the guides themselves, so they never go out of date.
TOPICS = [
    ("basics.parts_list", "box", "Parts list"),
    ("motors.wiring", "gear", "Motor driver wiring"),
    ("manual.overview", "phone", "Phone and voice control"),
    ("obstacle.overview", "radar", "Obstacle avoidance"),
    ("line.overview", "route", "Line following"),
    ("mode.all_in_one", "car", "All four in one sketch"),
    ("trouble.upload", "wrench", "Upload problems"),
]


@ensure_csrf_cookie
def index(request):
    assistant = get_assistant()
    kb = assistant.kb
    boards = [_board_summary(b) for b in kb.boards.values()]
    topics = [
        {"icon": icon, "label": label, "query": kb.chunk_by_id[cid].ask}
        for cid, icon, label in TOPICS
        if cid in kb.chunk_by_id
    ]
    return render(
        request,
        "index.html",
        {"boards": boards, "topics": topics, "default_board": settings.ROBOTO_DEFAULT_BOARD,
         "max_chars": settings.ROBOTO_MAX_QUESTION_CHARS},
    )


@require_POST
def api_chat(request):
    data = _json_body(request)
    if data is None:
        return JsonResponse({"error": "Send JSON like {\"message\": \"...\", \"board\": \"esp32\"}."}, status=400)

    message = str(data.get("message", "")).strip()
    limit = settings.ROBOTO_MAX_QUESTION_CHARS
    if len(message) > limit:
        return JsonResponse({"error": f"Please keep your question under {limit} characters."}, status=400)

    assistant = get_assistant()
    ctx = request.session.get(SESSION_CTX_KEY, {})
    reply = assistant.ask(message, board=data.get("board"), ctx=ctx)
    request.session[SESSION_CTX_KEY] = reply.context

    message_id = None
    if message and reply.mode != "empty":
        try:
            conv = _conversation(request, reply.board)
            row = Message.objects.create(
                conversation=conv,
                question=message,
                answer=reply.text,
                board=reply.board,
                mode=reply.mode,
                feature=reply.feature or "",
                kind=reply.kind or "",
                chunk_id=reply.chunk_id or "",
                score=reply.score,
            )
            message_id = row.pk
        except Exception:  # logging must never break the chat
            log.exception("Could not save the message")

    payload = reply.to_dict()
    payload.pop("context", None)  # keep the history on the server only
    payload["message_id"] = message_id
    return JsonResponse(payload)


@require_GET
def api_boards(request):
    assistant = get_assistant()
    return JsonResponse({"boards": [_board_summary(b) for b in assistant.kb.boards.values()]})


@require_POST
def api_feedback(request):
    data = _json_body(request)
    if data is None or "message_id" not in data or "helpful" not in data:
        return JsonResponse({"error": "Send {\"message_id\": 1, \"helpful\": true}."}, status=400)
    conv_id = request.session.get("roboto_conversation")
    updated = Message.objects.filter(pk=data["message_id"], conversation_id=conv_id).update(
        helpful=bool(data["helpful"])
    )
    if not updated:
        return JsonResponse({"error": "Message not found."}, status=404)
    return JsonResponse({"ok": True})


@require_POST
def api_reset(request):
    """Start a fresh chat (forget the last topic)."""
    request.session.pop(SESSION_CTX_KEY, None)
    request.session.pop("roboto_conversation", None)
    return JsonResponse({"ok": True})


@require_GET
def api_code(request, feature: str, board: str):
    """Download the Arduino sketch for a feature and board, e.g. /api/code/obstacle/uno/."""
    assistant = get_assistant()
    kb = assistant.kb
    if board not in kb.boards or feature not in kb.code_names():
        return JsonResponse({"error": "Unknown feature or board.", "features": kb.code_names(), "boards": list(kb.boards)}, status=404)
    try:
        code = render_code(feature, kb.board(board), kb)
    except KnowledgeError as exc:
        log.exception("Code template failed")
        return JsonResponse({"error": str(exc)}, status=500)
    response = HttpResponse(code, content_type="text/plain; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="roboto_{feature}_{board}.ino"'
    return response


@require_GET
def api_health(request):
    assistant = get_assistant()
    return JsonResponse(
        {
            "status": "ok",
            "boards": list(assistant.kb.boards),
            "guides": len(assistant.kb.chunks),
            "code_files": assistant.kb.code_names(),
            "helper_ai": {
                "enabled": assistant.llm.enabled,
                "running": assistant.llm.is_available(),
                "model": assistant.llm.model,
            },
        }
    )
