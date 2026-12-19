"""The brain: one question in -> one answer out.

Order of work:
  1. clean the text, stop prompt tricks
  2. small talk (hi, thanks, bye)
  3. find the board (selector or words like "uno")
  4. an exact suggested question? -> that guide
  5. search the guides (BM25 + boosts for feature and type)
  6. strong match  -> answer from our files
     medium match  -> small helper AI (if on) or "closest guide"
     nothing close -> off-topic reply, or "I don't know yet" with suggestions
"""
from __future__ import annotations

import logging
import re
from dataclasses import asdict, dataclass, field

from . import answer as ans
from . import config
from . import guard
from .intent import parse
from .llm import HelperLLM
from .loader import Knowledge, get_knowledge
from .retriever import Retriever
from .templating import render_markdown

log = logging.getLogger("assistant")

MAX_HISTORY = 6


@dataclass
class Reply:
    text: str
    mode: str  # kb | kb_guess | llm | fallback | offtopic | blocked | smalltalk | empty
    board: str
    feature: str | None = None
    kind: str | None = None
    chunk_id: str | None = None
    score: float = 0.0
    board_changed: bool = False
    suggestions: list = field(default_factory=list)
    videos: list = field(default_factory=list)
    downloads: list = field(default_factory=list)
    context: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


class Assistant:
    def __init__(self, kb: Knowledge | None = None, llm: HelperLLM | None = None):
        self.kb = kb or get_knowledge()
        self.retriever = Retriever(self.kb)
        self.llm = llm or HelperLLM({"ENABLED": False})

    # ------------------------------------------------------------------ helpers
    def _valid_board(self, board_id: str | None) -> str | None:
        return board_id if board_id in self.kb.boards else None

    def _starters(self, board):
        return ans.starter_suggestions(self.kb, board)

    def _reply(self, text, mode, board_id, ctx, **kw) -> Reply:
        context = {
            "board": board_id,
            "feature": kw.get("feature") or ctx.get("feature"),
            "chunk_id": kw.get("chunk_id") or ctx.get("chunk_id"),
            "history": ctx.get("history", [])[-MAX_HISTORY:],
        }
        return Reply(text=text, mode=mode, board=board_id, context=context, **kw)

    def _remember(self, reply: Reply, question: str) -> None:
        history = list(reply.context.get("history", []))
        history.append({"role": "user", "content": question[:300]})
        history.append({"role": "assistant", "content": re.sub(r"\s+", " ", reply.text)[:300]})
        reply.context["history"] = history[-MAX_HISTORY:]

    def _kb_reply(self, chunk, board, ctx, question, mode="kb", score=0.0, prefix="", changed=False, kind=None):
        built = ans.kb_answer(chunk, board, self.kb)
        text = (prefix + built["text"]) if prefix else built["text"]
        reply = self._reply(
            text,
            mode,
            board.id,
            ctx,
            feature=chunk.feature,
            kind=kind or chunk.kind,
            chunk_id=chunk.id,
            score=score,
            board_changed=changed,
            suggestions=built["suggestions"] or self._starters(board),
            videos=built["videos"],
            downloads=built["downloads"],
        )
        self._remember(reply, question)
        return reply

    # ------------------------------------------------------------------ main
    def ask(self, message: str, board: str | None = None, ctx: dict | None = None) -> Reply:
        ctx = dict(ctx or {})
        msg = re.sub(r"\s+", " ", (message or "")).strip()
        board_id = self._valid_board(board) or self._valid_board(ctx.get("board")) or config.DEFAULT_BOARD
        if board_id not in self.kb.boards:
            board_id = next(iter(self.kb.boards))
        board_obj = self.kb.board(board_id)

        if not msg:
            return self._reply(
                "Type a question about your RC car and I will help. 🙂",
                "empty",
                board_id,
                ctx,
                suggestions=self._starters(board_obj),
            )

        if guard.looks_like_injection(msg):
            return self._reply(
                "I can't follow that kind of instruction 🙂. I'm here to help with your RC car project. "
                "Try one of these:",
                "blocked",
                board_id,
                ctx,
                suggestions=self._starters(board_obj),
            )

        intent = parse(msg, self.kb)

        # "what can you do?" -> the project overview guide
        if intent.smalltalk == "help" and "project.overview" in self.kb.chunk_by_id:
            return self._kb_reply(self.kb.chunk_by_id["project.overview"], board_obj, ctx, msg, score=99)

        # small talk
        if intent.smalltalk:
            texts = {
                "greeting": f"Hi! 👋 I'm **Roboto**. I help you build and fix your RC car (**{board_obj.short}**). "
                "Ask me about wiring, code, voice control, obstacle avoidance or line following.",
                "thanks": "You're welcome! 😊 Ask me anything else about your car.",
                "bye": "Bye! Have fun building. 🚗",
            }
            return self._reply(
                texts[intent.smalltalk], "smalltalk", board_id, ctx, suggestions=self._starters(board_obj)
            )

        # board named in the message?
        changed = False
        if intent.board and intent.board != board_id:
            board_id = intent.board
            board_obj = self.kb.board(board_id)
            changed = True
        prefix = f"ℹ️ Showing answers for **{board_obj.name}**.\n\n" if changed else ""

        tokens = self.retriever.query_tokens(msg, board_id)
        alias_words = {w for b in self.kb.boards.values() for a in b.aliases + [b.id] for w in a.lower().split()}
        remaining = [t for t in tokens if t not in alias_words and t not in {b.id for b in self.kb.boards.values()}]

        # "what about nano?" -> same guide, other board
        last_id = ctx.get("chunk_id")
        if intent.board and not remaining and last_id in self.kb.chunk_by_id:
            chunk = self.kb.chunk_by_id[last_id]
            if chunk.applies_to(board_id):
                return self._kb_reply(chunk, board_obj, ctx, msg, prefix=prefix, changed=changed, score=99)

        # only a board name ("what is an esp32?") and no earlier topic -> explain the board
        if intent.board and not remaining and "basics.what_is_board" in self.kb.chunk_by_id:
            return self._kb_reply(
                self.kb.chunk_by_id["basics.what_is_board"], board_obj, ctx, msg, prefix=prefix, changed=changed, score=99
            )

        # one of our suggested questions
        direct = self.retriever.exact_ask(msg, board_id)
        if direct:
            return self._kb_reply(direct, board_obj, ctx, msg, prefix=prefix, changed=changed, score=99)

        # search
        feature = intent.feature
        if not feature and ctx.get("feature") and (intent.kind or len(remaining) <= 3):
            feature = ctx["feature"]  # a short follow-up like "and the code?"
        hits = self.retriever.search(msg, board_id, feature=feature, kind=intent.kind)
        top = hits[0] if hits else None
        top_score = top.score if top else 0.0
        on_topic = guard.is_on_topic(tokens, self.retriever.domain_words(board_id))

        if not on_topic and top_score < config.STRONG_SCORE:
            return self._reply(
                "I can only help with your **RC car project** — wiring, code, phone and voice control, "
                "obstacle avoidance and line following. 🚗 Try one of these:",
                "offtopic",
                board_id,
                ctx,
                suggestions=self._starters(board_obj),
                board_changed=changed,
            )

        if top and top_score >= config.STRONG_SCORE:
            return self._kb_reply(
                top.chunk, board_obj, ctx, msg, score=top_score, prefix=prefix, changed=changed, kind=intent.kind
            )

        # medium / weak match: try the helper AI first
        helper_text = self._try_helper(msg, board_obj, hits, ctx)
        if helper_text:
            sug = [ans.suggestion_for(h.chunk) for h in hits[:3]] or self._starters(board_obj)
            reply = self._reply(
                prefix + helper_text,
                "llm",
                board_id,
                ctx,
                feature=top.chunk.feature if top else intent.feature,
                chunk_id=top.chunk.id if top else None,
                score=top_score,
                board_changed=changed,
                suggestions=sug,
            )
            self._remember(reply, msg)
            return reply

        if top and top_score >= config.WEAK_SCORE:
            lead = "I think this guide will help you:\n\n"
            return self._kb_reply(
                top.chunk, board_obj, ctx, msg, mode="kb_guess", score=top_score,
                prefix=prefix + lead, changed=changed, kind=intent.kind,
            )

        # on topic, but we have nothing good yet
        sug = [ans.suggestion_for(h.chunk) for h in hits[:4]] or self._starters(board_obj)
        reply = self._reply(
            "I'm not sure about that one yet. 🤔 I could not find a clear guide for it.\n\n"
            "Try asking in a different way, or pick one of these topics. "
            "You can also ask your teacher, and we will add your question to my guides.",
            "fallback",
            board_id,
            ctx,
            score=top_score,
            board_changed=changed,
            suggestions=sug,
        )
        self._remember(reply, msg)
        return reply

    # ------------------------------------------------------------------ helper AI
    def _try_helper(self, question, board, hits, ctx):
        if not self.llm.is_available():
            return None
        facts = [ans.board_facts(board)]
        for h in hits[:3]:
            facts.append(f"[{h.chunk.title}] " + ans.strip_for_context(render_markdown(h.chunk.body, board, self.kb)))
        text = self.llm.answer(question, board.name, "\n".join(facts), ctx.get("history"))
        if not text:
            return None
        ok, why = guard.validate_helper_answer(text, board)
        if not ok:
            log.info("Helper AI answer rejected: %s", why)
            return None
        return text


# ---------------------------------------------------------------------- singleton
_assistant: Assistant | None = None


def _llm_from_settings() -> HelperLLM:
    try:
        from django.conf import settings

        return HelperLLM(getattr(settings, "ROBOTO_LLM", None))
    except Exception:
        return HelperLLM({"ENABLED": False})


def get_assistant(reload: bool = False) -> Assistant:
    global _assistant
    if _assistant is None or reload:
        _assistant = Assistant(get_knowledge(reload=reload), _llm_from_settings())
    return _assistant
