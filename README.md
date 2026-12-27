# callmodal — the CallModal Python SDK

> **CallModal isn't open for sign-ups yet**, so API keys and calls aren't available. These are early releases.
> [Join the waitlist](https://callmodal.com/waitlist) and we'll email you when it opens.

Place AI phone calls and manage agents, pathways, numbers, SMS and webhooks from Python, with typed sync and
asyncio clients for the CallModal REST API (Python 3.10–3.13). Every one of the 340 operations of the public
OpenAPI document has one method on `CallModal` and one on `AsyncCallModal`; request and response models are
pydantic v2 classes generated from the same document (`callmodal.models`).

## Install

```bash
pip install callmodal
# or: uv add callmodal
```

The package depends on `httpx`, `pydantic` (2.9 or later) and `typing-extensions`.

## Authentication

Every request sends an API key as `Authorization: Bearer <api key>`. Create a key in the dashboard under
**Settings → API keys** (guide: <https://docs.callmodal.com/quickstart/api-key/>) with the scopes your integration
needs, for example `calls:read` and `calls:write`. `cm_live_` keys place real calls; `cm_test_` keys are for
configuration and automated tests. The clients read the key from `CALLMODAL_API_KEY`; without a key the
constructor raises `CallModalError`.

```bash
export CALLMODAL_API_KEY=cm_live_...
```

## Quickstart

```python
from callmodal import CallModal

with CallModal() as client:  # reads CALLMODAL_API_KEY and CALLMODAL_BASE_URL
    sent = client.calls.send(phone_number="+14155550123", task="Confirm tomorrow's 3 pm appointment.")
    call = client.calls.get(str(sent.call_id))
    print(call.status.value, call.summary)
```

Next:

- [Python SDK guide](https://docs.callmodal.com/sdks/python/)
- [Runnable scripts](https://github.com/Callmodal/callmodal-python/tree/main/examples) for the main flows: send a
  call, stream its live events with asyncio, run a batch, test a pathway in chat, build and search a knowledge
  base, receive webhooks, paginate. They are also in the source distribution.

## Client

```python
import os
from callmodal import CallModal

client = CallModal(
    api_key=os.environ["CALLMODAL_API_KEY"],  # default: env CALLMODAL_API_KEY
    base_url="https://api.callmodal.com",     # default: env CALLMODAL_BASE_URL, else production
    timeout=30.0,                              # seconds or an httpx.Timeout
    max_retries=2,
    org_id=None,                               # sends X-CM-Org-Id: act on a sub-account
)

sent = client.calls.send(phone_number="+14155550123", task="Confirm tomorrow's appointment.")
call = client.calls.get(str(sent.call_id))
client.close()  # or use `with CallModal() as client:`
```

- Every request sends `Authorization: Bearer <api_key>` and a `User-Agent` of `callmodal-python/<version>`.
- Each POST gets an `Idempotency-Key` (a uuid4) unless you pass `idempotency_key="…"`, so retries are safe.
- Retries cover connection errors, 408, 409 `IDEMPOTENCY_IN_PROGRESS`, 429, 500, 502, 503,
  and 504: exponential backoff from 0.5 s with full jitter, capped at 8 s. A `Retry-After` of up to 60 seconds
  replaces the backoff delay.
- Each single-request method takes `timeout=`, which overrides the client timeout for that request. Iterators
  (cursor pages, `calls.list`, event streams) use the client timeout.
- Pass your own `http_client=httpx.Client(...)` (or `httpx.AsyncClient` for the async client) to control
  connection pooling or proxies. The SDK closes only clients it created itself.

## Resources

| Attribute | Tag(s) | Sub-resources |
|---|---|---|
| `calls` | Calls | (`memory_changes` from Memory) |
| `batches` | Batches | |
| `pathways` | Pathways | `.folders`, `.versions`, `.tests`, `.simulations` |
| `personas` | Personas | |
| `agents` | Agents, Experiments | `.versions`, `.experiments` |
| `tools` | Tools | |
| `knowledge` | Knowledge | `.documents`, `.vectors` (legacy `/v1/knowledgebases`) |
| `voices` | Voices | `.samples`, `.settings` |
| `numbers` | Numbers, Inbound | `.pools`, `.inbound`, `.sip_trunks` |
| `accounts` | Accounts (BYO Telnyx) | |
| `sms` | SMS | `.conversations`, `.brands`, `.campaigns`, `.tollfree_verifications`, `.whatsapp` |
| `widgets` | Widgets | `.threads` |
| `memory` | Memory | |
| `contacts` | Memory (contacts) | |
| `analysis` | Dispositions, Citations, Evals | `.dispositions`, `.citation_schemas`, `.evals` |
| `compliance` | Compliance | `.dnc` |
| `webhooks` | Webhooks | `.endpoints`, `.deliveries` |
| `billing` | Billing | |
| `usage` | Usage | |
| `analytics` | Analytics | |
| `org` | Org | `.members`, `.invitations`, `.secrets`, `.settings`, `.sso`, `.llm_provider`, `.sub_accounts` |
| `api_keys` | API Keys | `.agent_onboarding` |
| `audit_logs` | Audit Logs | |
| `health` | Health | |

**Naming.** A method is its operationId without the resource prefix, and without the sub-resource word for
sub-resources: `tools_get` → `tools.get`, `pathways_version_get` → `pathways.versions.get`,
`webhooks_endpoints_test` → `webhooks.endpoints.test`, `billing_invoice_pdf` → `billing.invoice_pdf`. The
exceptions:

- Python keywords take a trailing underscore: `pathways.import_`, `compliance.dnc.import_`.
- `calls.events` is the live SSE stream (`calls_events_stream`); `calls.events_list` is the stored JSON log.
- `webhooks.events` is the org event stream (`events_stream`).
- `org.me` is `me_get`; `org.sub_accounts.*` are the compat `orgs_*` operations; `health.get` is `health_get`.
- Duplicate compat aliases keep their own methods: `numbers.purchase` / `numbers.purchase_v1`,
  `numbers.inbound.update_label` / `update_label_v1`.

**Arguments.** Path parameters are positional strings (`client.tools.get("TL-…")`; pass `str(model.id)` for
UUID fields); query parameters and JSON body
fields are keyword arguments under their API names, passed through unchanged. A trailing underscore maps a Python
keyword to its API name (`from_=` → `from`, `global_=` → `global`), and pydantic models are dumped. In a body, an
explicit `None` is sent as `null` (it clears the field); in a query string, `None` is dropped. Operations whose
body is optional send no body when you pass no field.

**Results.** A legacy (compat) answer is parsed into its schema's model; an envelope answer's `data` is unwrapped
(`DataResponse[X]` → `X`, `DataResponse[list[X]]` → `list[X]`). CSV and subtitle downloads return `str`, audio
returns `bytes`, and `billing.invoice_pdf(invoice_id)` returns the presigned PDF URL from the redirect's
`Location` header without following it.

### One example per resource

The snippets assume `client = CallModal()` and ids from earlier calls; on `AsyncCallModal` the same methods are
awaited.

**calls** — send, read, and stop calls.

```python
sent = client.calls.send(phone_number="+14155550123", task="Say hello.", record=True)
text = client.calls.transcript(str(sent.call_id), format="text")  # "json" (default), "srt", "vtt"
client.calls.stop(str(sent.call_id))
```

**batches** — many calls with shared settings (`global_` is the API's `global`).

```python
batch = client.batches.create(
    label="Reminders",
    global_={"task": "Remind the person of their appointment tomorrow."},
    call_objects=[{"phone_number": "+14155550123"}, {"phone_number": "+14155550124"}],
)
progress = client.batches.get(str(batch.batch_id))
```

**pathways** — Conversational Pathways, their versions, and chat testing.

```python
versions = client.pathways.versions.list(pathway_id)
chat = client.pathways.chat_create(pathway_id=pathway_id)
reply = client.pathways.chat_send(str(chat.chat_id), message="What are your hours?")
```

**personas** — reusable agent configurations.

```python
persona = client.personas.create(
    name="Scheduling assistant",
    config={"name": "Maya", "prompt": "Help the caller book, move, or cancel a cleaning appointment."},
)
client.personas.publish(str(persona.persona_id))  # publishes the draft
```

**agents** — versioned agents, environment pins, and experiments.

```python
agent = client.agents.create(name="Front desk", description="Answers the main line.")
for item in client.agents.list():
    print(item.agent_id, item.name)
```

**tools** — HTTP tools the agent can call during a conversation.

```python
tool = client.tools.create(
    name="check_order",
    description="Look up an order's delivery status by order number.",
    url="https://shop.test/orders/status",
    method="POST",
    input_schema={"type": "object", "properties": {"order_number": {"type": "string"}}},
)
```

**knowledge** — knowledge bases from text, files, and web pages (ingestion runs in the background; wait until the
base's `status` is `COMPLETED` before searching).

```python
ingested = client.knowledge.text(name="Returns", text="Returns are accepted within 30 days.")
hits = client.knowledge.search(ingested.kb.id, query="How long can I return items?")
```

**memory** and **contacts** — what agents remember about callers.

```python
memory = client.memory.create(phone_number="+14155550123", name="Jordan")
context = client.memory.context(str(memory.id)).context
contact = client.contacts.create(phone_number="+14155550123", name="Jordan")
```

**voices** — the voice library, cloning, and text to speech.

```python
library = client.voices.list(language="en")
audio = client.voices.speak(text="Hello!", voice="Karen")  # bytes
```

**numbers** — search, buy, and configure phone numbers.

```python
available = client.numbers.available(country_code="US", area_code="415")
purchased = client.numbers.purchase(phone_number="+14155550199")
inbound = client.numbers.inbound.list()
```

**accounts** — bring your own Telnyx account.

```python
accounts = client.accounts.list()
```

**sms** — text messages and conversations.

```python
client.sms.send(
    user_number="+14155550123",
    agent_number="+14155550199",
    agent_message="Hi, this is Ava. Reply here to reschedule.",
)
conversations = client.sms.conversations.list()
```

**widgets** — the embeddable chat and voice widget.

```python
widget = client.widgets.create(name="Website", pathway_id=pathway_id)
html = client.widgets.embed_code(str(widget.widget_id)).html
```

**analysis** — dispositions, citation schemas, and evals.

```python
client.analysis.dispositions.create(tag="appointment_booked", description="A time was agreed.")
schemas = client.analysis.citation_schemas.list()
```

**compliance** — the do-not-call list.

```python
client.compliance.dnc.create(phone_number="+14155550123", reason="Caller asked not to be called.")
checked = client.compliance.dnc.check(phone_numbers=["+14155550123"])
```

**webhooks** — org webhook endpoints, deliveries, and the signing secret.

```python
endpoint = client.webhooks.endpoints.create(
    url="https://shop.test/webhooks/callmodal",
    event_types=["call.completed"],
)
event_types = client.webhooks.event_types_list()
```

**billing**, **usage**, and **analytics** — money and reports (windows are date-times with a time zone).

```python
balance = client.billing.balance_get()
usage = client.usage.get(from_="2026-12-01T00:00:00Z", to="2026-12-31T00:00:00Z")
overview = client.analytics.overview(from_="2026-12-01T00:00:00Z", to="2026-12-31T00:00:00Z")
```

**org**, **api_keys**, **audit_logs**, and **health** — administration.

```python
me = client.org.me()
key = client.api_keys.create(name="Zapier integration", scopes=["calls:read", "calls:write"])
recent = client.audit_logs.list(action="api_key.create")
status = client.health.get()
```

## Pagination

Envelope lists return a `SyncCursorPage[T]` (`AsyncCursorPage[T]` for the async client) holding the first page:
`.data`, `.has_more`, `.next_cursor`, `.next_page()`, `.iter_pages()`. Iterating the page walks every following
page:

```python
for entry in client.compliance.dnc.list(limit=100):
    print(entry.phone_number)

first = client.audit_logs.list(action="api_key.create")
print(len(first.data), first.has_more)
```

`calls.list(**filters)` is lazy and follows the server's cursor; `.first_page()` returns the first
`CallListResponse` (the only page that carries `total_count`):

```python
for call in client.calls.list(limit=50, status="completed"):
    print(call.call_id)
```

## Errors

Every error derives from `callmodal.CallModalError`. HTTP errors are `APIStatusError` subclasses carrying
`status_code`, `code`, `message`, `request_id`, and `body`: `BadRequestError` (400),
`AuthenticationError` (401), `InsufficientCreditsError` (402), `PermissionDeniedError` (403), `NotFoundError`
(404), `ConflictError` (409), `RateLimitError` (429), and `InternalServerError` (5xx). Transport failures raise
`APIConnectionError` or `APITimeoutError`.

```python
from callmodal import NotFoundError

try:
    client.personas.get("0193c5d2-0000-7000-8000-000000000000")
except NotFoundError as exc:
    print(exc.code, exc.request_id)
```

## Event streams

```python
stream = client.calls.events(str(sent.call_id))       # CallLiveEvent items of one call
for event in stream:
    print(event.type, event.message)

for event in client.webhooks.events(types=["call.*", "sms.received"]):  # the org's EnvelopeEventWebhook
    print(event.id, event.type.value)
```

Both reconnect after a dropped connection with `Last-Event-ID` (read it from `stream.last_event_id`; pass
`last_event_id=` to resume a stream you opened earlier). After a reconnect of the org stream, re-read current
state (for example `client.calls.active()`): events of the gap are not replayed.

## Uploads and audio

File arguments are bytes, a binary file object, a `pathlib.Path`, or a `(filename, content[, content_type])`
tuple. Without an explicit type, the content type is guessed from the filename.

```python
from pathlib import Path

client.compliance.dnc.import_(Path("opt-outs.csv"))
client.knowledge.upload(Path("faq.pdf"), name="FAQ")
client.voices.clone([Path("a.mp3"), Path("b.mp3")], name="Maya")
mp3 = client.voices.speak(voice="Maya", text="Hello there!", output_format="mp3_44100_128")
```

## Webhooks

```python
from callmodal import WebhookVerificationError, webhooks

try:
    event = webhooks.construct_event(raw_body, request_headers, secret=os.environ["CALLMODAL_WEBHOOK_SECRET"])
except WebhookVerificationError:
    ...  # answer 400
```

`webhooks.verify(payload, headers, secret, tolerance_s=300)` checks `X-CM-Signature` (`t=…,v1=…`; any `v1`
matches during a secret rotation) or the compat `X-Webhook-Signature` against the raw body bytes and returns
the parsed JSON. `construct_event` also validates it as `EnvelopeEventWebhook`, `BatchStatusWebhook`,
`LiveEventWebhook`, or `CallObject`, chosen by its keys. (The module `callmodal.webhooks` holds these helpers;
the attribute `client.webhooks` is the webhook management API.)
`webhooks.sign(payload, secret, timestamp=None)` returns the `X-CM-Timestamp`, `X-CM-Signature` and
`X-Webhook-Signature` headers of one secret, for signing test fixtures (`cm webhooks listen` uses it).

## Async

```python
import asyncio
from callmodal import AsyncCallModal


async def main() -> None:
    async with AsyncCallModal() as client:
        sent = await client.calls.send(phone_number="+14155550123", task="Say hello.")
        async for call in client.calls.list(limit=20):
            print(call.call_id)
        page = await client.webhooks.deliveries.list(status="failed")
        async for delivery in page:
            await client.webhooks.deliveries.replay(str(delivery.id))
        async for event in client.calls.events(str(sent.call_id)):
            print(event.type)


asyncio.run(main())
```

`calls.list`, `calls.events`, and `webhooks.events` return async iterables directly (no `await`); every other
method is a coroutine.

## Typing and versions

The package ships `py.typed`: results are typed pydantic models, and mypy and pyright see them. Request fields are
keyword arguments the server validates, so a misspelt field is a `BadRequestError`, not a type error.
`callmodal.__version__` is the installed version. The package follows semantic versioning, independently of the API
version; while it is below 1.0, a minor release may contain breaking changes.

## Help and contributing

- Documentation: <https://docs.callmodal.com>
- Questions: open an issue, or write to support@callmodal.com
- Security: please don't open a public issue; write to security@callmodal.com

This repository is generated from CallModal's platform repository, so a pull request here is applied there and
arrives with the next sync.
