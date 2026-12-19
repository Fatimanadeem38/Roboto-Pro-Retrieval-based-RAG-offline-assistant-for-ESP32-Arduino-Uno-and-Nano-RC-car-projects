# Roboto Pro — RC car helper (core)

Offline, free chatbot that helps students build an RC car with **ESP32, Arduino Uno or Arduino Nano**.
Four features: phone control, voice control, obstacle avoidance, line following.

## Run
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py runserver

## Where things are
| What | Where |
|---|---|
| Pin map of each board (single source of truth) | `knowledge/boards/*.json` |
| Guides (the answers) | `knowledge/topics/*.md` |
| Arduino code templates | `knowledge/code/` |
| Video list | `knowledge/videos.json` (add only links you have watched) |
| Test questions | `knowledge/eval_questions.json` |
| Search and thinking | `assistant/rag/` (`pipeline.py` is the entry point) |
| Web API | `assistant/views.py`, `assistant/urls.py` |

## Every time you edit a guide
    python manage.py check_knowledge     # broken placeholders, pin clashes, bad pins
    python manage.py eval_retrieval      # does each question still reach the right guide?
    python manage.py test                # everything

## Make the bot better every week
    python manage.py unanswered          # what students asked that it could not answer

## API
- `POST /api/chat/` `{"message": "...", "board": "esp32"}` (needs CSRF token)
- `GET /api/boards/`, `GET /api/code/<feature>/<board>/` (downloads .ino), `POST /api/feedback/`, `POST /api/reset/`, `GET /api/health/`

## Optional helper AI (off by default)
Install Ollama, run `ollama pull qwen2.5:1.5b`, then start with `ROBOTO_LLM_ENABLED=1`.
Its answers are checked by `rag/guard.py`: no links, no pin numbers outside the board's pin map, no unsafe tips.
