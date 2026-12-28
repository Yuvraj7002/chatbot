"""Unit tests for the rule-based chatbot and web server."""

import io
import json
import os
import threading
import unittest
from unittest.mock import patch
from urllib import error, request

from chatbot import get_response, is_exit_command, run_chatbot
from web_chatbot import create_server, get_server_config


class TestChatbot(unittest.TestCase):
    def test_predefined_replies(self) -> None:
        self.assertEqual(get_response("hello"), "Hi!")
        self.assertEqual(get_response("  Hello! "), "Hi!")
        self.assertEqual(get_response("how are you"), "I am fine, thanks!")
        self.assertEqual(get_response("How are you?"), "I am fine, thanks!")
        self.assertEqual(get_response("thanks"), "You're welcome!")
        self.assertEqual(get_response("bye"), "Goodbye!")
        self.assertEqual(get_response("BYE."), "Goodbye!")

    def test_empty_and_unknown_inputs(self) -> None:
        self.assertEqual(get_response("   "), "Please type something so we can chat.")
        self.assertIn("didn't understand", get_response("what is the weather"))

    def test_exit_command_detection(self) -> None:
        self.assertTrue(is_exit_command("bye"))
        self.assertTrue(is_exit_command("Quit!"))
        self.assertFalse(is_exit_command("hello"))

    def test_interactive_loop_io(self) -> None:
        inputs = ["hello", "how are you", "bye"]
        with patch("builtins.input", side_effect=inputs), patch(
            "sys.stdout", new_callable=io.StringIO
        ) as mock_stdout:
            run_chatbot()

        output = mock_stdout.getvalue()
        self.assertIn("Chatbot: Hi!", output)
        self.assertIn("Chatbot: I am fine, thanks!", output)
        self.assertIn("Chatbot: Goodbye!", output)


class TestWebChatbot(unittest.TestCase):
    def setUp(self) -> None:
        self.server = create_server(host="127.0.0.1", port=0)
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)

    def test_index_page_served(self) -> None:
        with request.urlopen(f"http://127.0.0.1:{self.port}/") as resp:
            self.assertEqual(resp.status, 200)
            html = resp.read().decode("utf-8")
            self.assertIn("Rule-Based Chatbot", html)

    def test_chat_endpoint_replies(self) -> None:
        cases = [
            ("hello", "Hi!", False),
            ("how are you", "I am fine, thanks!", False),
            ("bye", "Goodbye!", True),
        ]
        for msg, expected_reply, expected_exit in cases:
            req = request.Request(
                f"http://127.0.0.1:{self.port}/chat",
                data=json.dumps({"message": msg}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with request.urlopen(req) as resp:
                self.assertEqual(resp.status, 200)
                data = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(data["reply"], expected_reply)
                self.assertEqual(data["is_exit"], expected_exit)

    def test_health_endpoint(self) -> None:
        with request.urlopen(f"http://127.0.0.1:{self.port}/health") as resp:
            self.assertEqual(resp.status, 200)
            data = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(data, {"status": "ok"})

    def test_server_config_reads_env(self) -> None:
        with patch.dict(os.environ, {"HOST": "127.0.0.1", "PORT": "9090"}):
            self.assertEqual(get_server_config(), ("127.0.0.1", 9090))

    def test_chat_endpoint_rejects_invalid_json(self) -> None:
        req = request.Request(
            f"http://127.0.0.1:{self.port}/chat",
            data=b"not-json",
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with self.assertRaises(error.HTTPError) as ctx:
            request.urlopen(req)
        self.assertEqual(ctx.exception.code, 400)


if __name__ == "__main__":
    unittest.main()
