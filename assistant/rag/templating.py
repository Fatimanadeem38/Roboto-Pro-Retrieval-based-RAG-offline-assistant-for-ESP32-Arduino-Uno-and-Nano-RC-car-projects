"""Turns guide text and code templates into text for ONE board.

Guide (markdown) placeholders:
  {{pin:ENA}}            -> GPIO 13 / D5          (from boards/<board>.json)
  {{table:motor}}        -> a full pin table      (from signals.json + board pins)
  {{code:manual_voice}}  -> a fenced code block   (from code/manual_voice.ino)
  {{board}} {{board_short}} {{ide_board}} {{bt_name}} {{logic_v}} {{serial_baud}} ...
  {{#esp32}} ... {{/esp32}}   keep the lines only for that board or family
                              (esp32, avr, uno, nano). Put each tag on its own line
                              for blocks, or inline for short words.

Code templates (.ino) use:
  {{ENA}} {{IN1}} ...    -> raw pin value for code (27, A0 ...)
  //@if esp32 / //@else / //@end
  //@include pins        -> inserts code/_pins.inc
"""
from __future__ import annotations

import re

from .loader import Board, Knowledge, KnowledgeError


class TemplateError(KnowledgeError):
    pass


# ---------------------------------------------------------------- conditionals
_BLOCK = re.compile(
    r"^[ \t]*\{\{#(\w+)\}\}[ \t]*\n(.*?)^[ \t]*\{\{/\1\}\}[ \t]*(?:\n|$)", re.S | re.M
)
_INLINE = re.compile(r"\{\{#(\w+)\}\}(.*?)\{\{/\1\}\}", re.S)


def apply_conditionals(text: str, board: Board) -> str:
    tags = board.tags

    def block(m):
        return m.group(2) if m.group(1) in tags else ""

    def inline(m):
        return m.group(2) if m.group(1) in tags else ""

    text = _BLOCK.sub(block, text)
    return _INLINE.sub(inline, text)


# ---------------------------------------------------------------- variables
def _variables(board: Board) -> dict:
    return {
        "board": board.name,
        "board_short": board.short,
        "ide_board": board.ide_board,
        "bt_name": board.bluetooth.get("device_name", ""),
        "logic_v": f"{board.logic_voltage:g}V",
        "five_volt_pin": board.five_volt_pin,
        "sensor_power_pin": board.sensor_power_pin,
        "serial_baud": str(board.serial_baud),
    }


def _fill_simple(text: str, board: Board, strict: bool) -> str:
    variables = _variables(board)

    def pin(m):
        name = m.group(1)
        if name not in board.pins:
            if strict:
                raise TemplateError(f"Board '{board.id}' has no pin named {name}")
            return "(see the pin table)"
        return board.pin_label(name)

    text = re.sub(r"\{\{pin:(\w+)\}\}", pin, text)

    def var(m):
        key = m.group(1)
        if key in variables:
            return variables[key]
        if strict:
            raise TemplateError(f"Unknown placeholder {{{{{key}}}}}")
        return ""

    return re.sub(r"\{\{(\w+)\}\}", var, text)


# ---------------------------------------------------------------- tables
def _pick(connect: dict, board: Board):
    for key in (board.id, board.family, "all"):
        if key in connect:
            return connect[key]
    return None


def render_table(group: str, board: Board, kb: Knowledge, strict: bool = False) -> str:
    groups = kb.signals.get("groups", {})
    if group not in groups:
        if strict:
            raise TemplateError(f"Unknown table group: {group}")
        return ""
    g = groups[group]
    sigs = kb.signals["signals"]
    rows = []  # (part, connects, function, note)
    for name in g.get("signals", []):
        if name not in board.pins:
            continue
        s = sigs[name]
        note = _pick(s.get("note", {}), board) or ""
        rows.append((s["part"], board.pin_label(name), s["function"], note))
    for extra in g.get("extra_rows", []):
        connect = _pick(extra["connect"], board)
        if connect is None:
            continue
        rows.append((extra["part"], connect, extra["function"], ""))
    if not rows:
        return "_This part is not needed for your board._"

    has_note = any(r[3] for r in rows)
    head = f"| {g['part_title']} | Connects to ({board.short}) | What it does |"
    sep = "|---|---|---|"
    if has_note:
        head += " Note |"
        sep += "---|"
    lines = [head, sep]
    for part, conn, func, note in rows:
        line = f"| {part} | {conn} | {func} |"
        if has_note:
            line += f" {note} |"
        lines.append(line)
    return "\n".join(lines)


# ---------------------------------------------------------------- code
def render_code(name: str, board: Board, kb: Knowledge, strict: bool = False) -> str:
    path = kb.code_dir / f"{name}.ino"
    if not path.exists():
        if strict:
            raise TemplateError(f"Code template not found: {name}.ino")
        return "// (code not available)"
    text = _expand_includes(path.read_text(encoding="utf-8"), kb, depth=0)
    text = _code_conditionals(text, board)
    variables = {k.upper(): v for k, v in board.pins.items()}
    variables.update(
        {
            "BOARD": board.name,
            "SERIAL_BAUD": str(board.serial_baud),
            "BT_NAME": board.bluetooth.get("device_name", ""),
        }
    )

    def sub(m):
        key = m.group(1)
        if key in variables:
            return variables[key]
        if strict:
            raise TemplateError(f"{name}.ino: no value for {{{{{key}}}}} on board {board.id}")
        return "0"

    return re.sub(r"\{\{(\w+)\}\}", sub, text).strip() + "\n"


def _expand_includes(text: str, kb: Knowledge, depth: int) -> str:
    if depth > 3:
        raise TemplateError("Too many nested //@include lines")

    def repl(m):
        inc = kb.code_dir / f"_{m.group(1)}.inc"
        if not inc.exists():
            raise TemplateError(f"Missing include file: _{m.group(1)}.inc")
        return _expand_includes(inc.read_text(encoding="utf-8"), kb, depth + 1).rstrip("\n")

    return re.sub(r"^[ \t]*//@include[ \t]+(\w+)[ \t]*$", repl, text, flags=re.M)


def _code_conditionals(text: str, board: Board) -> str:
    out = []
    stack = []  # each item: [parent_active, this_branch_active, seen_else]
    active = True
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("//@if"):
            tag = stripped[len("//@if"):].strip()
            cond = tag in board.tags
            stack.append([active, cond, False])
            active = active and cond
            continue
        if stripped == "//@else":
            if not stack:
                raise TemplateError("//@else without //@if")
            parent, cond, _ = stack[-1]
            stack[-1][2] = True
            active = parent and not cond
            continue
        if stripped == "//@end":
            if not stack:
                raise TemplateError("//@end without //@if")
            parent, _, _ = stack.pop()
            active = parent
            continue
        if active:
            out.append(line)
    if stack:
        raise TemplateError("Missing //@end in a code template")
    return "\n".join(out)


# ---------------------------------------------------------------- main entry
def render_markdown(body: str, board: Board, kb: Knowledge, strict: bool = False) -> str:
    text = apply_conditionals(body, board)

    text = re.sub(
        r"\{\{table:(\w+)\}\}", lambda m: render_table(m.group(1), board, kb, strict), text
    )

    def code(m):
        return "```cpp\n" + render_code(m.group(1), board, kb, strict).rstrip("\n") + "\n```"

    text = re.sub(r"\{\{code:(\w+)\}\}", code, text)

    # Variables inside tables/signals (like {{board_short}}) and inside the small
    # text diagrams are filled last. Rendered code has no {{...}} left in it.
    text = _fill_simple(text, board, strict)
    return re.sub(r"\n{3,}", "\n\n", text).strip()
