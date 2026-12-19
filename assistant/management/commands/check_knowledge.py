"""Safety check for the knowledge files. Run it after every edit:

    python manage.py check_knowledge

It makes sure that no guide has a broken placeholder, no two parts share a pin,
the pin rules of each chip are respected, and every code file renders for every board.
"""
from django.core.management.base import BaseCommand, CommandError

from assistant.rag.loader import get_knowledge
from assistant.rag.templating import render_code, render_markdown

ESP32_INPUT_ONLY = {34, 35, 36, 39}
ESP32_FLASH = set(range(6, 12))
ESP32_STRAPPING = {0, 2, 12, 15}
AVR_PWM = {3, 5, 6, 9, 10, 11}
MOTOR_OUT = ["ENA", "ENB", "IN1", "IN2", "IN3", "IN4"]


class Command(BaseCommand):
    help = "Check guides, pin maps and code templates."

    def handle(self, *args, **options):
        kb = get_knowledge(reload=True)
        problems: list[str] = []

        # 1. pin rules per board
        for b in kb.boards.values():
            seen: dict[str, str] = {}
            for sig, pin in b.pins.items():
                if pin in seen:
                    problems.append(f"{b.id}: pin {pin} used by both {seen[pin]} and {sig}")
                seen[pin] = sig
            for sig in b.output_pins:
                if sig not in b.pins:
                    problems.append(f"{b.id}: output_pins lists unknown signal {sig}")
            if b.family == "esp32":
                for sig, pin in b.pins.items():
                    n = int(pin)
                    if n in ESP32_FLASH:
                        problems.append(f"{b.id}: {sig}=GPIO{n} is a flash pin")
                    if n in ESP32_STRAPPING:
                        problems.append(f"{b.id}: {sig}=GPIO{n} is a strapping pin")
                    if n in ESP32_INPUT_ONLY and sig in b.output_pins:
                        problems.append(f"{b.id}: {sig}=GPIO{n} is input-only but used as output")
            else:
                for sig in ("ENA", "ENB"):
                    if int(b.pins[sig]) not in AVR_PWM:
                        problems.append(f"{b.id}: {sig} must be a PWM pin (3,5,6,9,10,11)")
                for sig, pin in b.pins.items():
                    if pin in ("0", "1"):
                        problems.append(f"{b.id}: {sig} uses D{pin} which blocks uploads")

        # 2. chunk structure
        ids = [c.id for c in kb.chunks]
        for cid in {i for i in ids if ids.count(i) > 1}:
            problems.append(f"duplicate chunk id: {cid}")
        asks: dict[str, str] = {}
        for c in kb.chunks:
            for n in c.next:
                if n not in kb.chunk_by_id:
                    problems.append(f"{c.id}: next -> unknown chunk {n}")
            key = c.ask.strip().lower()
            if key in asks and asks[key] != c.id:
                problems.append(f"{c.id}: same suggested question as {asks[key]}")
            asks[key] = c.id
            if not c.ask.strip():
                problems.append(f"{c.id}: missing 'ask'")

        # 3. every guide and code file renders (strict) for every board
        for b in kb.boards.values():
            for c in kb.chunks_for(b.id):
                try:
                    out = render_markdown(c.body, b, kb, strict=True)
                    if "{{" in out or "}}" in out:
                        problems.append(f"{b.id}/{c.id}: unresolved placeholder")
                except Exception as exc:
                    problems.append(f"{b.id}/{c.id}: {exc}")
            for name in kb.code_names():
                try:
                    code = render_code(name, b, kb, strict=True)
                    if "{{" in code or "//@" in code:
                        problems.append(f"{b.id}/code {name}: leftover template tag")
                except Exception as exc:
                    problems.append(f"{b.id}/code {name}: {exc}")

        if problems:
            for p in problems:
                self.stderr.write(self.style.ERROR("✗ " + p))
            raise CommandError(f"{len(problems)} problem(s) found.")
        self.stdout.write(
            self.style.SUCCESS(
                f"✓ OK — {len(kb.boards)} boards, {len(kb.chunks)} guides, {len(kb.code_names())} code files"
            )
        )
