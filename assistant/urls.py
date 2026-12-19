from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("api/chat/", views.api_chat, name="api_chat"),
    path("api/boards/", views.api_boards, name="api_boards"),
    path("api/feedback/", views.api_feedback, name="api_feedback"),
    path("api/reset/", views.api_reset, name="api_reset"),
    path("api/code/<slug:feature>/<slug:board>/", views.api_code, name="api_code"),
    path("api/health/", views.api_health, name="api_health"),
]
