# MCP — Sampling

**What it is:** A mechanism that lets a **server** request an LLM completion **from the client/host**, i.e. the server can ask the host's model to generate text — reversing the usual direction (normally host→server for tools/resources).

## Why it exists
- Lets servers be "agentic" themselves without needing their own API keys/model access.
- Keeps the human/host in control of model usage, cost, and safety even when a server needs LLM reasoning as part of its own logic (e.g. summarizing intermediate data, deciding next steps).

## Flow
1. Server sends a `sampling/createMessage` request to the client, including messages, model preferences, system prompt, max tokens, etc.
2. Client (host) **reviews and can modify/reject** the request — this is a deliberate human-in-the-loop checkpoint.
3. If approved, host forwards to its LLM, gets a completion.
4. Client can again review the completion before returning it to the server.
5. Result sent back to the server as the response.

## Key parameters in the request
- `messages` — conversation context to sample from.
- `modelPreferences` — hints (cost/speed/intelligence priority) rather than a hard model pin, since the client controls which actual model is used.
- `systemPrompt`, `maxTokens`, `temperature`, `stopSequences` — usual generation controls.

## Design notes
- Explicitly **not** meant to let servers silently rack up model calls — double human-in-the-loop (before request goes to model, and before result goes back to server) is core to the design.
- Currently the least widely implemented of the primitives (support varies across hosts) — worth checking client support before relying on it.
