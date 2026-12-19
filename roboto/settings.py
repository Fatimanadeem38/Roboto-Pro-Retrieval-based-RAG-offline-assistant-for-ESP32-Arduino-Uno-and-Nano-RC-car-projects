"""
Settings for the Roboto RC-car assistant.

Everything works offline. The only optional online/local service is the small
"helper" AI (see ROBOTO_LLM below), and it is OFF unless you turn it on.
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def _env_bool(name: str, default: bool) -> bool:
    return os.environ.get(name, str(default)).strip().lower() in {"1", "true", "yes", "on"}


# ---------------------------------------------------------------- security
# Set DJANGO_SECRET_KEY in the environment for any real deployment.
SECRET_KEY = os.environ.get(
    "DJANGO_SECRET_KEY", "dev-only-change-me-roboto-not-for-production"
)
DEBUG = _env_bool("DJANGO_DEBUG", True)
ALLOWED_HOSTS = [h for h in os.environ.get("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1,[::1],testserver").split(",") if h]

# ---------------------------------------------------------------- apps
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "assistant",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "roboto.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "roboto.wsgi.application"
ASGI_APPLICATION = "roboto.asgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = []  # admin is only for the teacher/owner

LANGUAGE_CODE = "en"
TIME_ZONE = "Asia/Karachi"
USE_I18N = False
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ---------------------------------------------------------------- Roboto
# Folder that holds boards/, topics/, code/, videos.json
ROBOTO_KNOWLEDGE_DIR = Path(os.environ.get("ROBOTO_KNOWLEDGE_DIR", BASE_DIR / "knowledge"))

# Board used when the student has not chosen one yet.
ROBOTO_DEFAULT_BOARD = "esp32"

# Longest question we accept (characters).
ROBOTO_MAX_QUESTION_CHARS = 1200

# Optional small "helper" AI that runs ON THE SAME COMPUTER (free, no internet).
# It uses Ollama (https://ollama.com). If Ollama is not installed or not running
# the chatbot simply keeps working from the knowledge files.
ROBOTO_LLM = {
    "ENABLED": _env_bool("ROBOTO_LLM_ENABLED", False),
    "URL": os.environ.get("ROBOTO_LLM_URL", "http://localhost:11434"),
    "MODEL": os.environ.get("ROBOTO_LLM_MODEL", "qwen2.5:1.5b"),
    "TIMEOUT_SECONDS": float(os.environ.get("ROBOTO_LLM_TIMEOUT", "40")),
}

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "loggers": {"assistant": {"handlers": ["console"], "level": "INFO"}},
}
