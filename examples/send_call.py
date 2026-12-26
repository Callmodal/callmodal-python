"""Place an outbound call, wait for it to finish, and log its transcript.

CALLMODAL_API_KEY=... python examples/send_call.py +14155550123
"""

from __future__ import annotations

import logging
import sys
import time

from callmodal import CallModal

logging.basicConfig(level=logging.INFO, format="%(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger("example")


FINAL_STATUSES = {"completed", "failed", "no-answer", "busy", "canceled"}


def main(phone_number: str) -> None:
    with CallModal() as client:
        sent = client.calls.send(
            phone_number=phone_number,
            task="Confirm tomorrow's 3 pm appointment. Ask whether the time still works.",
            max_duration=5,
            record=True,
        )
        call_id = str(sent.call_id)
        log.info("call %s: %s", call_id, sent.status)

        while (status := client.calls.get(call_id).status.value) not in FINAL_STATUSES:
            log.info("status: %s", status)
            time.sleep(5)

        log.info("%s", client.calls.transcript(call_id, format="text"))


if __name__ == "__main__":
    if len(sys.argv) != 2:  # noqa: PLR2004
        sys.exit("usage: python examples/send_call.py <E.164 phone number>")
    main(sys.argv[1])
