"""Create a knowledge base from text, wait for ingestion, search it, and delete it again.

CALLMODAL_API_KEY=... python examples/knowledge_base.py
"""

from __future__ import annotations

import logging
import time

from callmodal import CallModal

logging.basicConfig(level=logging.INFO, format="%(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger("example")


POLICY = (
    "Items can be returned within 30 days of delivery with the receipt. "
    "Refunds go back to the original payment method within 5 business days."
)


def main() -> None:
    with CallModal() as client:
        kb_id = client.knowledge.text(name="Returns policy", text=POLICY).kb.id
        try:
            while (status := client.knowledge.get(kb_id).status.value) == "PROCESSING":
                time.sleep(2)
            log.info("knowledge base %s: %s", kb_id, status)
            for hit in client.knowledge.search(kb_id, query="How long do refunds take?", top_k=3):
                log.info("%.3f %s", hit.score, hit.content)
        finally:
            client.knowledge.delete(kb_id)


if __name__ == "__main__":
    main()
