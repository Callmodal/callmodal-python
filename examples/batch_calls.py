"""Start a batch of calls from a list of numbers and poll it until it finishes.

CALLMODAL_API_KEY=... python examples/batch_calls.py +14155550123 +14155550124
"""

from __future__ import annotations

import logging
import sys
import time

from callmodal import CallModal

logging.basicConfig(level=logging.INFO, format="%(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger("example")


FINAL_STATUSES = {"completed", "stopped", "failed"}


def main(numbers: list[str]) -> None:
    with CallModal() as client:
        batch = client.batches.create(
            label="Appointment reminders",
            global_={"task": "Remind the person of their appointment tomorrow at 3 pm.", "max_duration": 3},
            call_objects=[{"phone_number": number} for number in numbers],
        )
        log.info("batch %s: %s, %d calls", batch.batch_id, batch.status, batch.calls_total)

        while True:
            progress = client.batches.get(str(batch.batch_id))
            log.info(
                "%s: %d/%d completed, %d failed",
                progress.status,
                progress.calls_completed,
                progress.calls_total,
                progress.calls_failed,
            )
            if progress.status in FINAL_STATUSES:
                return
            time.sleep(10)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        sys.exit("usage: python examples/batch_calls.py <E.164 number> [<E.164 number> ...]")
    main(sys.argv[1:])
