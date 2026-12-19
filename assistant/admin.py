from django.contrib import admin

from .models import Conversation, Message


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ("created_at", "board", "mode", "chunk_id", "score", "helpful", "short_question")
    list_filter = ("mode", "board", "helpful", "feature")
    search_fields = ("question", "answer", "chunk_id")
    date_hierarchy = "created_at"

    @admin.display(description="Question")
    def short_question(self, obj):
        return obj.question[:80]


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ("id", "board", "created_at")
