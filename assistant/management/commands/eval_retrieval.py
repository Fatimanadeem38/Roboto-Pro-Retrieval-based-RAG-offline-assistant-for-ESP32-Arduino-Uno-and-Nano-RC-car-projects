"""Score the bot on a list of real-looking questions.

    python manage.py eval_retrieval            # summary + every miss
    python manage.py eval_retrieval -v 2       # also print every question

Use it before and after you change the knowledge files or the thresholds in rag/config.py.
"""
import json

from django.core.management.base import BaseCommand

from assistant.rag import config
from assistant.rag.pipeline import Assistant
from assistant.rag.loader import get_knowledge


class Command(BaseCommand):
    help = "Check that questions reach the expected guide."

    def add_arguments(self, parser):
        parser.add_argument("--file", default=None, help="Path to a questions JSON (default knowledge/eval_questions.json)")
        parser.add_argument("--strong", type=float, default=None, help="Try another STRONG_SCORE")
        parser.add_argument("--weak", type=float, default=None, help="Try another WEAK_SCORE")

    def handle(self, *args, **opts):
        if opts["strong"] is not None:
            config.STRONG_SCORE = opts["strong"]
        if opts["weak"] is not None:
            config.WEAK_SCORE = opts["weak"]
        kb = get_knowledge(reload=True)
        path = opts["file"] or (config.knowledge_dir() / "eval_questions.json")
        with open(path, encoding="utf-8") as fh:
            cases = json.load(fh)
        bot = Assistant(kb)  # helper AI off, so the test is the same on every computer

        total = len(cases)
        top1 = strong = wrong_strong = off_ok = off_total = 0
        misses = []
        for case in cases:
            r = bot.ask(case["q"], board=case["board"])
            exp = case["expect"]
            if exp == "OFFTOPIC":
                off_total += 1
                ok = r.mode == "offtopic"
                off_ok += ok
            else:
                ok = r.chunk_id == exp
                top1 += ok
                if r.mode == "kb":
                    strong += 1
                    if not ok:
                        wrong_strong += 1  # confident AND wrong: the worst kind of error
            line = f"{'✓' if ok else '✗'} {case['q']!r:52} -> {r.mode:9} {r.chunk_id} ({r.score:.1f})"
            if not ok:
                misses.append(line + f"   expected {exp}")
            if opts["verbosity"] >= 2:
                self.stdout.write(line)

        for m in misses:
            self.stdout.write(self.style.WARNING(m))
        on = total - off_total
        self.stdout.write("")
        self.stdout.write(f"thresholds: STRONG={config.STRONG_SCORE}  WEAK={config.WEAK_SCORE}")
        self.stdout.write(f"right guide      : {top1}/{on}  ({100*top1/on:.0f}%)")
        self.stdout.write(f"answered directly: {strong}/{on}  (confident answers)")
        self.stdout.write(f"confident+wrong  : {wrong_strong}   <- keep this at 0")
        self.stdout.write(f"off-topic caught : {off_ok}/{off_total}")
