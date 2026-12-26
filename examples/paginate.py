"""Walk cursor-paginated lists: the first page alone, then every item of every page.

CALLMODAL_API_KEY=... python examples/paginate.py
"""

from __future__ import annotations

import logging

from callmodal import CallModal

logging.basicConfig(level=logging.INFO, format="%(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger("example")


def main() -> None:
    with CallModal() as client:
        page = client.audit_logs.list(limit=20)
        log.info("first page: %d entries, more: %s", len(page.data), page.has_more)
        for entry in page.data:
            log.info("%s %s", entry.created_at, entry.action)

        completed = sum(call.status.value == "completed" for call in client.calls.list(limit=100))
        log.info("completed calls: %d", completed)


if __name__ == "__main__":
    main()
