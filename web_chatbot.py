"""Lightweight local web server for the rule-based chatbot."""

from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from typing import Tuple

from chatbot import get_response, is_exit_command

HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Rule-Based Chatbot</title>
  <style>
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: Arial, Helvetica, sans-serif;
      background: #f0f4f8;
      color: #1e293b;
      display: flex;
      justify-content: center;
      align-items: center;
      min-height: 100vh;
      padding: 16px;
    }
    .chat-card {
      width: 100%;
      max-width: 480px;
      background: #ffffff;
      border: 1px solid #cbd5e1;
      border-radius: 12px;
      overflow: hidden;
      box-shadow: 0 8px 24px rgba(15, 23, 42, 0.08);
      display: flex;
      flex-direction: column;
      height: 75vh;
      max-height: 640px;
    }
    .header {
      padding: 16px 20px;
      background: #3b82f6;
      color: #ffffff;
      border-bottom: 1px solid #2563eb;
    }
    .header h1 {
      margin: 0;
      font-size: 1.05rem;
      font-weight: 600;
    }
    .header p {
      margin: 4px 0 0;
      font-size: 0.85rem;
      color: #e0f2fe;
    }
    .messages {
      flex: 1;
      overflow-y: auto;
      padding: 16px;
      display: flex;
      flex-direction: column;
      gap: 10px;
      background: #ffffff;
    }
    .msg {
      max-width: 80%;
      padding: 10px 14px;
      border-radius: 12px;
      line-height: 1.4;
      font-size: 0.95rem;
      word-wrap: break-word;
    }
    .msg.bot {
      align-self: flex-start;
      background: #e2e8f0;
      color: #1e293b;
      border-bottom-left-radius: 4px;
    }
    .msg.user {
      align-self: flex-end;
      background: #3b82f6;
      color: #ffffff;
      border-bottom-right-radius: 4px;
    }
    .composer {
      display: flex;
      gap: 8px;
      padding: 12px;
      border-top: 1px solid #cbd5e1;
      background: #f8fafc;
    }
    .composer input {
      flex: 1;
      padding: 10px 12px;
      border-radius: 8px;
      border: 1px solid #cbd5e1;
      background: #ffffff;
      color: #1e293b;
      font-size: 0.95rem;
      outline: none;
    }
    .composer input:focus {
      border-color: #3b82f6;
    }
    .composer button {
      padding: 10px 16px;
      border: none;
      border-radius: 8px;
      background: #3b82f6;
      color: #ffffff;
      font-weight: 600;
      cursor: pointer;
    }
    .composer button:hover {
      background: #2563eb;
    }
  </style>
</head>
<body>
  <div class="chat-card">
    <div class="header">
      <h1>Rule-Based Chatbot</h1>
      <p>Try saying: hello, how are you, thanks, help, or bye</p>
    </div>
    <div id="messages" class="messages">
      <div class="msg bot">Hi! Type 'hello', 'how are you', or 'bye'.</div>
    </div>
    <form id="chat-form" class="composer">
      <input id="message-input" type="text" placeholder="Type a message..." autocomplete="off" required />
      <button type="submit">Send</button>
    </form>
  </div>

  <script>
    const form = document.getElementById("chat-form");
    const input = document.getElementById("message-input");
    const messages = document.getElementById("messages");

    function appendMessage(text, sender) {
      const div = document.createElement("div");
      div.className = "msg " + sender;
      div.textContent = text;
      messages.appendChild(div);
      messages.scrollTop = messages.scrollHeight;
    }

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      const text = input.value.trim();
      if (!text) return;

      appendMessage(text, "user");
      input.value = "";

      try {
        const res = await fetch("/chat", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ message: text })
        });
        const data = await res.json();
        appendMessage(data.reply || "No response.", "bot");
      } catch (err) {
        appendMessage("Error contacting chatbot server.", "bot");
      }
    });
  </script>
</body>
</html>
"""


class ChatbotRequestHandler(BaseHTTPRequestHandler):
    """HTTP handler serving the chat page and JSON /chat endpoint."""

    def _send_bytes(self, status: int, content_type: str, body: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if self.path in ("/", "/index.html"):
            self._send_bytes(
                HTTPStatus.OK,
                "text/html; charset=utf-8",
                HTML_PAGE.encode("utf-8"),
            )
            return
        if self.path == "/health":
            health_body = json.dumps({"status": "ok"}).encode("utf-8")
            self._send_bytes(HTTPStatus.OK, "application/json; charset=utf-8", health_body)
            return
        self._send_bytes(HTTPStatus.NOT_FOUND, "text/plain; charset=utf-8", b"Not Found")

    def do_POST(self) -> None:
        if self.path != "/chat":
            self._send_bytes(HTTPStatus.NOT_FOUND, "text/plain; charset=utf-8", b"Not Found")
            return

        content_length = int(self.headers.get("Content-Length", "0"))
        raw_body = self.rfile.read(content_length)

        try:
            payload = json.loads(raw_body.decode("utf-8"))
            if not isinstance(payload, dict) or not isinstance(payload.get("message", ""), str):
                raise ValueError("Invalid payload")
        except (UnicodeDecodeError, json.JSONDecodeError, ValueError):
            error_body = json.dumps({"error": "Expected JSON object with string 'message'."}).encode("utf-8")
            self._send_bytes(HTTPStatus.BAD_REQUEST, "application/json; charset=utf-8", error_body)
            return

        message = payload.get("message", "")
        reply = get_response(message)
        response_body = json.dumps(
            {"reply": reply, "is_exit": is_exit_command(message)}
        ).encode("utf-8")
        self._send_bytes(HTTPStatus.OK, "application/json; charset=utf-8", response_body)

    def log_message(self, format: str, *args: object) -> None:
        """Suppress noisy default HTTP access logs during normal or test runs."""
        return


def create_server(host: str = "127.0.0.1", port: int = 8000) -> ThreadingHTTPServer:
    """Create a configured ThreadingHTTPServer instance."""
    return ThreadingHTTPServer((host, port), ChatbotRequestHandler)


def get_server_config() -> Tuple[str, int]:
    """Read host and port from environment variables for local or cloud hosting."""
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "8000"))
    return host, port


def run_server(host: str = "0.0.0.0", port: int = 8000) -> Tuple[str, int]:
    """Start the chatbot web server and block until interrupted."""
    server = create_server(host=host, port=port)
    actual_host, actual_port = server.server_address[:2]
    print(f"Chatbot web server running at http://localhost:{actual_port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return str(actual_host), int(actual_port)


if __name__ == "__main__":
    cfg_host, cfg_port = get_server_config()
    run_server(host=cfg_host, port=cfg_port)
