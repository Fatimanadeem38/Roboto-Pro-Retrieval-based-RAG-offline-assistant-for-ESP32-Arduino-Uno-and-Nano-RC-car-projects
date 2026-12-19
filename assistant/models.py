from django.db import models


class Conversation(models.Model):
    """One browser session. No names, no accounts, no personal data."""

    session_key = models.CharField(max_length=64, db_index=True)
    board = models.CharField(max_length=20, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"Conversation {self.pk} ({self.board or 'no board'})"


class Message(models.Model):
    """One question and the answer we gave. Used to find what students ask that we cannot answer."""

    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name="messages")
    question = models.TextField()
    answer = models.TextField()
    board = models.CharField(max_length=20)
    mode = models.CharField(max_length=12)  # kb, kb_guess, llm, fallback, offtopic, blocked, smalltalk
    feature = models.CharField(max_length=30, blank=True)
    kind = models.CharField(max_length=20, blank=True)
    chunk_id = models.CharField(max_length=60, blank=True)
    score = models.FloatField(default=0.0)
    helpful = models.BooleanField(null=True, blank=True)  # thumbs up / down
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"[{self.mode}] {self.question[:60]}"
