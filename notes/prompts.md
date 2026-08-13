# MCP — Prompts

**What they are:** User-controlled, reusable prompt templates / workflows that a server exposes — pre-packaged instructions or multi-step interaction patterns the user can explicitly invoke (like slash commands).

## Key characteristics
- Each prompt has: `name`, optional `description`, and an optional list of `arguments` (name, description, required flag).
- Surfaced to the user explicitly (e.g. as a slash-command menu or picker) — not silently injected by the model.

## Operations
- `prompts/list` — enumerate available prompts (+ their argument schemas).
- `prompts/get` — fetch a specific prompt with arguments filled in; server returns a sequence of messages (can include embedded resources) ready to send to the model.
- `notifications/prompts/list_changed` — prompt list changed.

## Contrast with tools/resources
- Tools: model decides ("automatic").
- Resources: app/user decides what context to attach ("attach data").
- Prompts: **user** decides to invoke a specific workflow ("run this template") — highest level of user control among the three primitives.

## Use cases
- Standardized workflows: "summarize PR," "explain this error," "draft release notes" — server defines the exact prompt structure/best practice, user just picks it and fills in args.
- Good for encoding domain expertise/repeatable workflows server-side rather than relying on ad hoc user phrasing.
