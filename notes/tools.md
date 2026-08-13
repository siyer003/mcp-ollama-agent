# MCP — Tools

**What they are:** Model-controlled actions — functions the LLM can decide to invoke to perform work or produce side effects (calling an API, writing a file, running a query). Analogous to function calling.

## Key characteristics
- **Model-controlled**: the LLM decides when to call a tool (unlike resources, which are app/user-controlled).
- Each tool has: `name`, `description`, and an `inputSchema` (JSON Schema) defining expected params.
- Server exposes tools via `tools/list`; host calls one via `tools/call`.

## Lifecycle
1. Client calls `tools/list` → gets available tools + schemas.
2. Host injects tool definitions into the model's context.
3. Model emits a tool call request (name + args).
4. Host/client relays to server via `tools/call`.
5. Server executes, returns result (text, image, or structured content) — or an error.
6. Result fed back into model's context to continue reasoning.

## Result format
- Response contains a `content` array (text/image/audio blocks).
- `isError: true` flag lets tool-level errors be reported back to the model (not a protocol-level failure) so the model can retry/adapt.

## Notifications
- `notifications/tools/list_changed` — server tells client the tool list changed (e.g. dynamic capability), client should re-fetch.

## Design/safety notes
- Because tools can have side effects, hosts are expected to get **human-in-the-loop approval** before executing (especially for destructive/irreversible actions).
- Good tool descriptions matter a lot — they're the model's only guide to when/how to use the tool.
- Keep tools narrow and composable rather than one giant multi-purpose tool.
