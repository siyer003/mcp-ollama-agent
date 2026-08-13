## MCP Client & Server with Ollama
A small Model Context Protocol (MCP) project demonstrating MCP tools, resources, prompts, LLM tool calling, and streaming.

The client uses Ollama + Gemma 4 and communicates with the MCP server over stdio.

Architecture
                 ┌─────────────┐
                 │   Gemma 4   │
                 │   Ollama    │
                 └──────┬──────┘
                        │
                 Tool calls / text
                        │
                 ┌──────▼──────┐
                 │ MCP Client  │
                 │   Python    │
                 └──────┬──────┘
                        │ stdio
                 ┌──────▼──────┐
                 │ MCP Server  │
                 ├─────────────┤
                 │ Tools       │
                 │ Resources   │
                 │ Prompts     │
                 └─────────────┘
## Features
Tools — get_note and search_notes
Resources — notes://index and notes://{key}
Prompts — reusable prompts for summarizing and comparing notes
Tool calling — Gemma decides when an MCP tool is needed
Agent loop — executes MCP tools and feeds results back to Gemma
Streaming — streams Gemma's final responses to the terminal
stdio transport — client automatically starts the MCP server
Setup

## Requirements:

Python 3.12+
uv
Ollama
Gemma 4

### Install dependencies:

uv sync

### Pull the model:

ollama pull gemma4

### Run:

uv run mcp_client.py
Example
Query: Search my notes for MCP architecture

[tool call] search_notes({'keyword': 'MCP architecture'})

Assistant: ...

Resources can also be accessed directly:

Query: /index

["sampling", "resources", "architecture", "prompts", "tools"]

## Project Structure
.
├── mcp_client.py
├── mcp_server.py
├── note_service.py
├── notes/
├── pyproject.toml
├── uv.lock
├── README.md
└── .gitignore

## Purpose

A hands-on project to understand MCP client/server architecture, LLM tool calling, and agent loops without using a higher-level agent framework.