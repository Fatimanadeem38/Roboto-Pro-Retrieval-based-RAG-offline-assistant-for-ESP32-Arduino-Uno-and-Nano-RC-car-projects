"""Reads the knowledge folder: boards, pin signals, guides (chunks), videos."""
from __future__ import annotations

import json
import re
import threading
from dataclasses import dataclass, field
from pathlib import Path

from .config import knowledge_dir


class KnowledgeError(Exception):
    """Something is wrong inside the knowledge files."""


@dataclass
class Board:
    id: str
    family: str  # "esp32" or "avr"
    name: str
    short: str
    aliases: list
    logic_voltage: float
    five_volt_pin: str
    sensor_power_pin: str
    serial_baud: int
    ide_board: str
    bluetooth: dict
    pins: dict
    pwm_pins: list = field(default_factory=list)
    output_pins: list = field(default_factory=list)
    input_pins: list = field(default_factory=list)

    def pin_code(self, signal: str) -> str:
        """The text to put inside Arduino code, e.g. 27 or A0."""
        return self.pins[signal]

    def pin_label(self, signal: str) -> str:
        """The text a student sees, e.g. GPIO 27, D7 or A0."""
        value = self.pins[signal]
        if self.family == "esp32":
            return f"GPIO {value}"
        return value if value.upper().startswith("A") else f"D{value}"

    @property
    def tags(self) -> set:
        return {self.id, self.family}


@dataclass
class Chunk:
    id: str
    feature: str
    kind: str
    title: str
    keywords: list
    ask: str
    next: list
    video: str
    boards: list  # ["all"] or board ids
    body: str
    source: str

    def applies_to(self, board_id: str) -> bool:
        return "all" in self.boards or board_id in self.boards


@dataclass
class Knowledge:
    root: Path
    boards: dict
    signals: dict
    chunks: list
    videos: dict

    def __post_init__(self):
        self.chunk_by_id = {c.id: c for c in self.chunks}

    def board(self, board_id: str) -> Board:
        if board_id not in self.boards:
            raise KnowledgeError(f"Unknown board: {board_id}")
        return self.boards[board_id]

    def chunks_for(self, board_id: str) -> list:
        return [c for c in self.chunks if c.applies_to(board_id)]

    @property
    def code_dir(self) -> Path:
        return self.root / "code"

    def code_names(self) -> list:
        return sorted(p.stem for p in self.code_dir.glob("*.ino") if not p.name.startswith("_"))


_HEADER = re.compile(r"^<!--\s*(id:.*?)\s*-->\s*$", re.M)


def _parse_header(raw: str, source: str) -> dict:
    meta = {}
    for part in raw.split("|"):
        if ":" not in part:
            continue
        key, _, value = part.partition(":")
        meta[key.strip().lower()] = value.strip()
    for required in ("id", "feature", "kind", "title"):
        if not meta.get(required):
            raise KnowledgeError(f"{source}: chunk header is missing '{required}': {raw[:80]}")
    return meta


def parse_chunks(text: str, source: str) -> list:
    chunks = []
    matches = list(_HEADER.finditer(text))
    for i, m in enumerate(matches):
        meta = _parse_header(m.group(1), source)
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        body = text[start:end].strip("\n")
        boards = [b.strip() for b in meta.get("boards", "all").split(",") if b.strip()]
        chunks.append(
            Chunk(
                id=meta["id"],
                feature=meta["feature"],
                kind=meta["kind"],
                title=meta["title"],
                keywords=[k.strip() for k in meta.get("keywords", "").split(",") if k.strip()],
                ask=meta.get("ask", meta["title"]),
                next=[n.strip() for n in meta.get("next", "").split(",") if n.strip()],
                video=meta.get("video", ""),
                boards=boards or ["all"],
                body=body.strip(),
                source=source,
            )
        )
    return chunks


def _load_board(path: Path) -> Board:
    data = json.loads(path.read_text(encoding="utf-8"))
    try:
        return Board(
            id=data["id"],
            family=data["family"],
            name=data["name"],
            short=data["short"],
            aliases=data.get("aliases", []),
            logic_voltage=float(data["logic_voltage"]),
            five_volt_pin=data["five_volt_pin"],
            sensor_power_pin=data["sensor_power_pin"],
            serial_baud=int(data["serial_baud"]),
            ide_board=data["ide_board"],
            bluetooth=data.get("bluetooth", {}),
            pins={k: str(v) for k, v in data["pins"].items()},
            pwm_pins=[str(p) for p in data.get("pwm_pins", [])],
            output_pins=data.get("output_pins", []),
            input_pins=data.get("input_pins", []),
        )
    except KeyError as exc:
        raise KnowledgeError(f"{path.name}: missing field {exc}") from exc


def load_knowledge(root: Path | None = None) -> Knowledge:
    root = Path(root) if root else knowledge_dir()
    if not root.exists():
        raise KnowledgeError(f"Knowledge folder not found: {root}")

    boards = {}
    for path in sorted((root / "boards").glob("*.json")):
        board = _load_board(path)
        boards[board.id] = board
    if not boards:
        raise KnowledgeError("No board files found in knowledge/boards")

    signals = json.loads((root / "signals.json").read_text(encoding="utf-8"))

    chunks = []
    for path in sorted((root / "topics").glob("*.md")):
        chunks.extend(parse_chunks(path.read_text(encoding="utf-8"), path.name))
    seen = set()
    for c in chunks:
        if c.id in seen:
            raise KnowledgeError(f"Duplicate chunk id: {c.id}")
        seen.add(c.id)

    videos_path = root / "videos.json"
    videos = json.loads(videos_path.read_text(encoding="utf-8")).get("topics", {}) if videos_path.exists() else {}

    return Knowledge(root=root, boards=boards, signals=signals, chunks=chunks, videos=videos)


_lock = threading.Lock()
_cached: Knowledge | None = None


def get_knowledge(reload: bool = False) -> Knowledge:
    """Load once, then reuse (thread safe)."""
    global _cached
    with _lock:
        if _cached is None or reload:
            _cached = load_knowledge()
        return _cached
