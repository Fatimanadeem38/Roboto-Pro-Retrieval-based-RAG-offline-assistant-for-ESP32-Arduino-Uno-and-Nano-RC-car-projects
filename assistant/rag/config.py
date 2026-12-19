"""Settings for the RAG part. Kept free of Django imports so it can be tested alone."""
from pathlib import Path

DEFAULT_KNOWLEDGE_DIR = Path(__file__).resolve().parents[2] / "knowledge"

# --- retrieval decision points (tuned with `manage.py eval_retrieval`) ---
STRONG_SCORE = 9.0    # at or above: answer straight from the knowledge files
WEAK_SCORE = 3.5      # between WEAK and STRONG: ask the helper AI (if it is on) or show best guess
FEATURE_BOOST = 0.35  # +35% when the chunk is about the feature the student is talking about
KIND_BOOST = 0.30     # default boost when the chunk type matches (wiring, concept...)
# When a student clearly asks for code or reports a problem, that must win over an overview.
KIND_BOOSTS = {"code": 1.2, "troubleshoot": 0.6}
EXPANSION_WEIGHT = 0.5  # synonyms count half as much as the student's own words
TOP_K = 5

DEFAULT_BOARD = "esp32"


def knowledge_dir() -> Path:
    """Folder with boards/, topics/, code/, videos.json (can be changed in Django settings)."""
    try:
        from django.conf import settings

        configured = getattr(settings, "ROBOTO_KNOWLEDGE_DIR", None)
        if configured:
            return Path(configured)
    except Exception:  # Django not configured (plain Python use)
        pass
    return DEFAULT_KNOWLEDGE_DIR
