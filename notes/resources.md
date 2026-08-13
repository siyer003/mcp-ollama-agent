# MCP — Resources

**What they are:** Application-controlled (or user-controlled) data exposed by a server for context — files, DB records, API responses, logs, etc. The model reads them; it doesn't decide to fetch them the way it does with tools (typically the host/user attaches them).

## Key characteristics
- Identified by a **URI** (e.g. `file:///path/to/log.txt`, `postgres://db/table/schema`, custom schemes).
- Each has: `uri`, `name`, optional `description`, `mimeType`.
- Two forms:
  - **Direct resources** — fixed, listed via `resources/list`.
  - **Resource templates** — parameterized URIs (RFC 6570 URI templates) for dynamic resource sets, listed via `resources/templates/list`.

## Operations
- `resources/list` — enumerate available resources.
- `resources/read` — fetch contents of a specific resource by URI; returns text or binary (base64) blobs.
- `resources/subscribe` — client subscribes to a resource for change notifications.
- `notifications/resources/updated` — server pushes when a subscribed resource changes.
- `notifications/resources/list_changed` — the overall resource list changed.

## Contrast with tools
- Resources = "here's data you can read" (passive, like GET).
- Tools = "here's an action you can trigger" (active, like POST, has side effects).
- Deciding *what* to attach as context is generally a host/user decision, not left purely to the model — keeps context usage predictable and user-approved.

## Common use cases
- Exposing files, config, DB rows, logs, screenshots, tickets/issues as attachable context in a chat UI (e.g. an "@" mention picker).
