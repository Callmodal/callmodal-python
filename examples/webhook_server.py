"""A minimal webhook receiver: verify the signature on the raw body, then handle the event.

    CALLMODAL_WEBHOOK_SECRET=... python examples/webhook_server.py

To test locally, run ``cm webhooks listen --forward-to http://localhost:3000/webhooks`` and use the CLI
signing secret (``client.webhooks.cli_secret_get()``), which differs from the org's delivery secret.
"""

from __future__ import annotations

import logging
import os
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

from callmodal import WebhookVerificationError, models, webhooks

logging.basicConfig(level=logging.INFO, format="%(message)s")
log = logging.getLogger("example")

SECRET = os.environ.get("CALLMODAL_WEBHOOK_SECRET", "")


class Handler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:
        # Verify the exact bytes that arrived, before any JSON parsing.
        raw_body = self.rfile.read(int(self.headers.get("Content-Length", "0")))
        try:
            event = webhooks.construct_event(raw_body, dict(self.headers.items()), SECRET)
        except WebhookVerificationError:
            self.send_error(400, "invalid signature")
            return
        if isinstance(event, models.EnvelopeEventWebhook):
            log.info("event %s (%s)", event.type.value, event.id)
        else:
            log.info("%s received", type(event).__name__)
        self.send_response(204)
        self.end_headers()


if __name__ == "__main__":
    if not SECRET:
        sys.exit("set CALLMODAL_WEBHOOK_SECRET to the endpoint's signing secret")
    log.info("listening on http://localhost:3000/webhooks")
    HTTPServer(("127.0.0.1", 3000), Handler).serve_forever()
