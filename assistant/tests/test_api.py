"""Tests for the web API (uses Django's test client, a fresh temporary database)."""
import json

from django.test import Client, TestCase

from assistant.models import Message


def post(client, url, data):
    return client.post(url, data=json.dumps(data), content_type="application/json")


class ApiTests(TestCase):
    def test_health(self):
        r = self.client.get("/api/health/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["status"], "ok")
        self.assertFalse(r.json()["helper_ai"]["enabled"])

    def test_boards(self):
        ids = {b["id"] for b in self.client.get("/api/boards/").json()["boards"]}
        self.assertEqual(ids, {"esp32", "uno", "nano"})

    def test_chat_saves_message_and_hides_internal_context(self):
        r = post(self.client, "/api/chat/", {"message": "how do I wire the ultrasonic sensor", "board": "uno"})
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertEqual(data["mode"], "kb")
        self.assertEqual(data["board"], "uno")
        self.assertNotIn("context", data)
        self.assertEqual(Message.objects.count(), 1)

    def test_conversation_context_is_kept_in_the_session(self):
        post(self.client, "/api/chat/", {"message": "how do I wire the ultrasonic sensor", "board": "esp32"})
        r = post(self.client, "/api/chat/", {"message": "what about nano?", "board": "esp32"}).json()
        self.assertEqual(r["board"], "nano")
        self.assertTrue(r["board_changed"])

    def test_bad_input(self):
        self.assertEqual(self.client.post("/api/chat/", data="not json", content_type="application/json").status_code, 400)
        self.assertEqual(post(self.client, "/api/chat/", {"message": "x" * 1201}).status_code, 400)
        self.assertEqual(self.client.get("/api/chat/").status_code, 405)

    def test_unknown_board_falls_back_to_default(self):
        r = post(self.client, "/api/chat/", {"message": "hi", "board": "mega"}).json()
        self.assertEqual(r["board"], "esp32")

    def test_feedback_only_for_own_messages(self):
        msg_id = post(self.client, "/api/chat/", {"message": "what parts do I need"}).json()["message_id"]
        ok = post(self.client, "/api/feedback/", {"message_id": msg_id, "helpful": False})
        self.assertEqual(ok.status_code, 200)
        self.assertIs(Message.objects.get(pk=msg_id).helpful, False)
        other = Client()
        post(other, "/api/chat/", {"message": "hi there"})
        self.assertEqual(post(other, "/api/feedback/", {"message_id": msg_id, "helpful": True}).status_code, 404)

    def test_code_download(self):
        r = self.client.get("/api/code/obstacle/uno/")
        self.assertEqual(r.status_code, 200)
        self.assertIn("roboto_obstacle_uno.ino", r["Content-Disposition"])
        self.assertIn("const int TRIG = 11;", r.content.decode())
        self.assertEqual(self.client.get("/api/code/nothing/uno/").status_code, 404)
        self.assertEqual(self.client.get("/api/code/obstacle/mega/").status_code, 404)

    def test_csrf_is_enforced(self):
        strict = Client(enforce_csrf_checks=True)
        r = strict.post("/api/chat/", data=json.dumps({"message": "hi"}), content_type="application/json")
        self.assertEqual(r.status_code, 403)

    def test_index_page_loads(self):
        r = self.client.get("/")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "ESP32")
