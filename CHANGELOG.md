# Changelog

## 0.1.1 (unreleased)

- New sub-namespaces, each with sync and async methods: `pathways.templates`, `pathways.builder`,
  `org.integrations`, `numbers.sip_trunks` and `sms.whatsapp`. The SDK now covers all 340 operations of the public
  API; 0.1.0 covered 312.
- Models regenerated from the current `openapi/openapi.json`.
- Project links point to the public repository, `github.com/Callmodal/callmodal-python`.

## 0.1.0 (2026-12-21)

First release of the `callmodal` Python SDK (specs/26 §2).

- Sync `CallModal` and asyncio `AsyncCallModal` clients: API key and base URL from the environment, `org_id`
  for sub-accounts, automatic `Idempotency-Key` on POSTs, retries with exponential backoff and `Retry-After`,
  typed errors for every status of the error catalog (specs/31).
- Pydantic v2 models generated from `openapi/openapi.json` (`callmodal.models`), drift-checked in CI.
- Resources covering all 312 operations of the public API, each with a sync and an async method: calls, batches,
  pathways, personas, agents, tools, knowledge, voices, numbers, accounts, sms, widgets, memory, contacts,
  analysis, compliance, webhooks, billing, usage, analytics, org, api_keys, audit_logs, health.
- Cursor pages (`SyncCursorPage` / `AsyncCursorPage`) that iterate every page, and the lazy legacy call list.
- Server-sent event streams with `Last-Event-ID` resume: `calls.events` (live call events) and
  `webhooks.events` (the org's envelope events).
- Multipart uploads (DNC and batch CSVs, knowledge documents, voice samples), audio downloads as bytes, and
  `billing.invoice_pdf` returning the presigned PDF URL of the redirect.
- `callmodal.webhooks.verify` and `construct_event` for `X-CM-Signature` (with secret rotation) and the compat
  `X-Webhook-Signature`.
- `numbers.purchase` / `numbers.purchase_v1` return `NumberPurchasedResponse | NumberOrderPendingResponse`: a
  202 answer (carrier order still pending, no `inbound`) parses as `NumberOrderPendingResponse`.
- `webhooks.cli_secret_get()` (the caller's derived `cm webhooks listen` secret, `whsec_cli_...`),
  `callmodal.webhooks.sign` (the delivery signature headers for one secret), and `OrgEventStream.raw()` (frames
  with the exact JSON text the server sent).
- `api_keys.agent_onboarding.get(request_id, poll_secret=...)` takes the `poll_secret` of the `create` answer and
  sends it as the `X-Poll-Secret` header the API requires.
