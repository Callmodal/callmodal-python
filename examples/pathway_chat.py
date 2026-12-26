"""Create a small Conversational Pathway and test its draft in a text chat, without a phone call.

CALLMODAL_API_KEY=... python examples/pathway_chat.py
"""

from __future__ import annotations

import logging

from callmodal import CallModal

logging.basicConfig(level=logging.INFO, format="%(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger("example")


START_NODE = {
    "id": "start",
    "type": "Default",
    "data": {
        "name": "Greeting",
        "isStart": True,
        "prompt": "Greet the caller and answer: the shop is open 9 am to 5 pm, Monday to Friday.",
    },
}


def main() -> None:
    with CallModal() as client:
        pathway = client.pathways.create(name="Example: opening hours", nodes=[START_NODE], edges=[])
        pathway_id = str(pathway.pathway_id)
        try:
            chat = client.pathways.chat_create(pathway_id=pathway_id)
            log.info("agent: %s", " ".join(chat.assistant_messages))
            reply = client.pathways.chat_send(str(chat.chat_id), message="Are you open on Saturday?")
            log.info("agent: %s", " ".join(reply.assistant_messages))
        finally:
            client.pathways.delete(pathway_id)


if __name__ == "__main__":
    main()
