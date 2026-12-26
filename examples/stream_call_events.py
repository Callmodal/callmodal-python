"""Place a call with the asyncio client and log its live events as they happen.

CALLMODAL_API_KEY=... python examples/stream_call_events.py +14155550123
"""

from __future__ import annotations

import asyncio
import logging
import sys

from callmodal import AsyncCallModal

logging.basicConfig(level=logging.INFO, format="%(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger("example")


async def main(phone_number: str) -> None:
    async with AsyncCallModal() as client:
        sent = await client.calls.send(
            phone_number=phone_number,
            task="Introduce yourself and ask how the person's day is going.",
            max_duration=2,
        )
        # The stream reconnects with Last-Event-ID after a dropped connection and ends with the call.
        async for event in client.calls.events(str(sent.call_id)):
            log.info("%s %s", event.type, event.message)


if __name__ == "__main__":
    if len(sys.argv) != 2:  # noqa: PLR2004
        sys.exit("usage: python examples/stream_call_events.py <E.164 phone number>")
    asyncio.run(main(sys.argv[1]))
