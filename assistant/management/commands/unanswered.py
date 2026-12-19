"""List what students asked that the bot could not answer well.

    python manage.py unanswered            # fallback + guesses + thumbs-down, newest first
    python manage.py unanswered --days 7

Read this list, then add a guide (or more keywords) to the knowledge files. This is how
the bot gets better every week without any AI service.
"""
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db.models import Q
from django.utils import timezone

from assistant.models import Message


class Command(BaseCommand):
    help = "Show questions with no good answer."

    def add_arguments(self, parser):
        parser.add_argument("--days", type=int, default=30)
        parser.add_argument("--limit", type=int, default=50)

    def handle(self, *args, **opts):
        since = timezone.now() - timedelta(days=opts["days"])
        rows = (
            Message.objects.filter(created_at__gte=since)
            .filter(Q(mode__in=["fallback", "kb_guess", "llm"]) | Q(helpful=False))
            .order_by("-created_at")[: opts["limit"]]
        )
        if not rows:
            self.stdout.write("Nothing to fix. 🎉")
            return
        for m in rows:
            tag = "👎" if m.helpful is False else "  "
            self.stdout.write(f"{tag} [{m.mode:8}] [{m.board:5}] {m.question[:90]!r}  -> {m.chunk_id or '-'} ({m.score:.1f})")
