"""Optional small helper AI that runs on the SAME computer through Ollama (free, offline).

If Ollama is not installed, not running, or turned off in settings, every method
returns None / False and the chatbot keeps working from the knowledge files.
"""
from __future__ import annotations

import json
import logging
import time
import urllib.error
import urllib.request

log = logging.getLogger("assistant")

SYSTEM_PROMPT = """You are Roboto, a friendly helper for students who build an RC car.
Their board is: {board}.
The car has four features: phone control, voice control, obstacle avoidance (HC-SR04 ultrasonic sensor) and line following (IR sensors).

Rules you must follow:
1. Use very simple words and short sentences. Explain step by step. Give one small real-life example.
2. Stay on topic: RC cars, robotics, electronics, and Arduino or ESP32 for this car. If the question is about something else, say: "I can only help with your RC car project."
3. NEVER invent pin numbers, voltages or wire connections. For pins and wiring use ONLY the facts below. If the facts do not cover it, say: "Please check the wiring guide for the exact pins."
4. If you are not sure, say that you are not sure.
5. Do not write web links. Do not write long code. Use at most 120 words.

FACTS (from our guides):
{facts}
"""


class HelperLLM:
    def __init__(self, config: dict | None):
        cfg = config or {}
        self.enabled = bool(cfg.get("ENABLED", False))
        self.url = str(cfg.get("URL", "http://localhost:11434")).rstrip("/")
        self.model = cfg.get("MODEL", "qwen2.5:1.5b")
        self.timeout = float(cfg.get("TIMEOUT_SECONDS", 40))
        self._checked_at = 0.0
        self._available = False

    # -------------------------------------------------------------- status
    def is_available(self) -> bool:
        if not self.enabled:
            return False
        now = time.monotonic()
        if now - self._checked_at < 20:  # do not ping on every question
            return self._available
        self._checked_at = now
        try:
            with urllib.request.urlopen(f"{self.url}/api/tags", timeout=1.5) as resp:
                self._available = resp.status == 200
        except (urllib.error.URLError, OSError, ValueError):
            self._available = False
        return self._available

    # -------------------------------------------------------------- ask
    def answer(self, question: str, board_name: str, facts: str, history: list | None = None) -> str | None:
        if not self.is_available():
            return None
        messages = [{"role": "system", "content": SYSTEM_PROMPT.format(board=board_name, facts=facts or "(none)")}]
        for m in (history or [])[-4:]:
            if m.get("role") in {"user", "assistant"} and m.get("content"):
                messages.append({"role": m["role"], "content": str(m["content"])[:400]})
        messages.append({"role": "user", "content": question})
        body = json.dumps(
            {
                "model": self.model,
                "messages": messages,
                "stream": False,
                "options": {"temperature": 0.2, "num_predict": 300},
            }
        ).encode("utf-8")
        req = urllib.request.Request(
            f"{self.url}/api/chat", data=body, headers={"Content-Type": "application/json"}
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            text = (data.get("message") or {}).get("content", "").strip()
            return text or None
        except (urllib.error.URLError, OSError, ValueError, json.JSONDecodeError) as exc:
            log.warning("Helper AI failed: %s", exc)
            self._available = False
            return None
