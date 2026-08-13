# MCP — Architecture

**What it is:** Model Context Protocol — an open standard (from Anthropic) for connecting LLM applications to external data sources and tools in a consistent way. Think "USB-C for AI apps."

## Core roles
- **Host** — the AI application the user interacts with (e.g. Claude Desktop, an IDE, a custom agent app). Owns the LLM session and orchestrates everything.
- **Client** — lives inside the host, maintains a 1:1 stateful connection to a single server. A host can run multiple clients (one per server).
- **Server** — a lightweight process that exposes capabilities (tools, resources, prompts) to clients over the protocol. Usually wraps an existing API, DB, or local system.

## Transport layer
- **stdio** — server runs as a local subprocess, communicates over stdin/stdout. Used for local tools/scripts.
- **HTTP + SSE (or Streamable HTTP)** — server runs remotely; used for hosted/remote servers, supports streaming.
- Message format: **JSON-RPC 2.0** for all communication (requests, responses, notifications).

## Session lifecycle
1. **Initialize** — client and server exchange protocol version + capabilities (what each side supports).
2. **Capability negotiation** — server advertises which primitives it supports (tools/resources/prompts/sampling) and their features.
3. **Operation** — client calls list/get/invoke methods as needed.
4. **Shutdown** — clean connection teardown.

## Design principles
- Servers are simple and composable — each does one thing well.
- Servers shouldn't need to know about other servers or the overall app.
- Security/trust: hosts must gate tool calls behind user consent; servers only see what's explicitly shared.
- Capability-based: servers declare upfront what they support so clients don't probe blindly.
