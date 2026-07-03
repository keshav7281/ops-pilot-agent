"""Free local web demo for OpsPilot using only the Python standard library."""

from __future__ import annotations

import html
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

from .domain import build_ticket_plan


DEFAULT_MESSAGE = "Urgent: I was charged twice for invoice INV-2042. Please help me today."


def render_page(result: dict | None = None, message: str = DEFAULT_MESSAGE) -> str:
    result_html = ""
    if result is not None:
        escaped_json = html.escape(json.dumps(result, indent=2))
        result_html = f"<section><h2>Ticket Plan</h2><pre>{escaped_json}</pre></section>"

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>OpsPilot Agent Demo</title>
  <style>
    :root {{
      color-scheme: light;
      --ink: #18212f;
      --muted: #647084;
      --line: #d9e0ea;
      --bg: #f7f9fc;
      --panel: #ffffff;
      --accent: #176b87;
      --good: #27745f;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: Arial, Helvetica, sans-serif;
      background: var(--bg);
      color: var(--ink);
    }}
    main {{
      max-width: 980px;
      margin: 0 auto;
      padding: 32px 18px;
    }}
    header {{
      border-bottom: 1px solid var(--line);
      margin-bottom: 24px;
      padding-bottom: 18px;
    }}
    h1 {{ margin: 0 0 8px; font-size: 34px; }}
    p {{ color: var(--muted); line-height: 1.55; }}
    form, section {{
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 18px;
      margin-bottom: 18px;
    }}
    label {{ display: block; font-weight: 700; margin-bottom: 8px; }}
    textarea {{
      width: 100%;
      min-height: 150px;
      border: 1px solid var(--line);
      border-radius: 6px;
      padding: 12px;
      font: inherit;
      resize: vertical;
    }}
    button {{
      margin-top: 12px;
      border: 0;
      border-radius: 6px;
      padding: 11px 16px;
      background: var(--accent);
      color: white;
      font-weight: 700;
      cursor: pointer;
    }}
    pre {{
      white-space: pre-wrap;
      overflow-wrap: anywhere;
      background: #101820;
      color: #eaf2f8;
      border-radius: 6px;
      padding: 16px;
    }}
    .pill {{
      display: inline-block;
      border: 1px solid var(--line);
      border-radius: 999px;
      padding: 6px 10px;
      margin: 4px 6px 4px 0;
      color: var(--good);
      background: #eef8f5;
      font-size: 14px;
    }}
  </style>
</head>
<body>
  <main>
    <header>
      <h1>OpsPilot Agent</h1>
      <p>Business request triage with ADK agent code, MCP policy tools, and security guardrails.</p>
      <span class="pill">ADK</span><span class="pill">MCP Server</span><span class="pill">Security Features</span>
    </header>
    <form method="post">
      <label for="message">Customer request</label>
      <textarea id="message" name="message">{html.escape(message)}</textarea>
      <button type="submit">Generate Ticket Plan</button>
    </form>
    {result_html}
  </main>
</body>
</html>"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        self._send(render_page())

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        payload = self.rfile.read(length).decode("utf-8")
        message = parse_qs(payload).get("message", [DEFAULT_MESSAGE])[0]
        plan = build_ticket_plan(message).to_dict()
        self._send(render_page(plan, message))

    def log_message(self, format: str, *args) -> None:
        return

    def _send(self, body: str) -> None:
        encoded = body.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)


def main() -> None:
    server = ThreadingHTTPServer(("127.0.0.1", 8080), Handler)
    print("OpsPilot demo running at http://127.0.0.1:8080")
    server.serve_forever()


if __name__ == "__main__":
    main()
