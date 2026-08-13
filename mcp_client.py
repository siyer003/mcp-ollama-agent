import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
import ollama
import json
from mcp.types import TextContent, TextResourceContents

OLLAMA_MODEL = "gemma4"

def mcp_tools_to_ollama(mcp_tools):
    """Convert MCP Tool objects into Ollama's function-calling schema."""
    return [
        {
            "type": "function",
            "function": {
                "name": t.name,
                "description": t.description or "",
                "parameters": t.input_schema,
            },
        }
        for t in mcp_tools
    ]
    
async def run_agent_loop(session: ClientSession, ollama_tools: list, messages: list) -> str:
    while True:
        response = ollama.chat(
            model=OLLAMA_MODEL,
            messages=messages,
            tools=ollama_tools,
            stream=True,  # Enable streaming for real-time responses
        )
        content = ""
        thinking = ""
        tool_calls = []

        # Accumulate the streamed response
        for chunk in response:
            msg = chunk["message"]

            if msg.get("thinking"):
                thinking += msg["thinking"]

            if msg.get("content"):
                text = msg["content"]
                content += text
                print(text, end="", flush=True)

            if msg.get("tool_calls"):
                tool_calls.extend(msg["tool_calls"])

        print()
        # Build the complete assistant message and add it to history
        assistant_message = {
            "role": "assistant",
            "content": content,
        }

        if tool_calls:
            assistant_message["tool_calls"] = tool_calls

        messages.append(assistant_message)
        # msg = response["message"]
        # messages.append(msg)
        # # --- TEMP DEBUG ---
        # print("RAW MESSAGE:", msg)
        # print("CONTENT:", repr(msg.get("content")))
        # print("TOOL_CALLS:", msg.get("tool_calls"))
        # # ------------------

                # No tool calls -> final response
        if not tool_calls:
            return content

        # Execute requested MCP tools
        for call in tool_calls:
            fn_name = call["function"]["name"]
            fn_args = call["function"]["arguments"]

            if isinstance(fn_args, str):
                fn_args = json.loads(fn_args)

            print(f"\n[tool call] {fn_name}({fn_args})")

            result = await session.call_tool(
                name=fn_name,
                arguments=fn_args,
            )

            result_text = "\n".join(
                block.text
                for block in result.content
                if isinstance(block, TextContent)
            )

            messages.append({
                "role": "tool",
                "content": result_text,
                "name": fn_name,
            })


async def load_resource_context(session: ClientSession, uri: str) -> str:
    """Fetch an MCP resource and return its text so you can inject it as context."""
    
    result = await session.read_resource(uri)
    return "\n".join(c.text for c in result.contents if isinstance(c, TextResourceContents))


async def load_prompt_messages(session: ClientSession, name: str, arguments: dict):
    """Fetch a stored MCP prompt template as ready-to-use chat messages."""
    result = await session.get_prompt(name, arguments)
    messages = []
    for m in result.messages:
        if isinstance(m.content, TextContent):
            messages.append({"role": m.role, "content": m.content.text})
        
    return messages

async def chat_loop(session: ClientSession) -> None:
    """Run an interactive chat loop"""
    print("\nMCP Client Started!")
    print("Type your queries, or use commands:")
    print("  /note <key>              - view a note resource")
    print("  /index                   - list all note keys")
    print("  /summarize <key>         - summarize a note via prompt")
    print("  /compare <topic1> <topic2> - compare two topics via prompt")
    print("  quit                     - exit")
    tools_response = await session.list_tools()
    ollama_tools = mcp_tools_to_ollama(tools_response.tools)
    messages = []
    while True:
        try:
            query = (await asyncio.to_thread(input, "\nQuery: ")).strip()
        except EOFError:
            break

        if query.lower() == 'quit':
            break

        try:
            # --- resource commands ---
            if query.startswith("/note "):
                key = query.removeprefix("/note ").strip()
                content = await load_resource_context(session, f"notes://{key}")
                print(f"\n{content}")
                continue

            if query == "/index":
                content = await load_resource_context(session, "notes://index")
                print(f"\n{content}")
                continue

            # --- prompt commands ---
            if query.startswith("/summarize "):
                key = query.removeprefix("/summarize ").strip()
                prompt_msgs = await load_prompt_messages(session, "summarize_note", {"key": key})
                messages.extend(prompt_msgs)
                response = await run_agent_loop(session, ollama_tools, messages)
                print("\n" + response)
                continue

            if query.startswith("/compare "):
                parts = query.removeprefix("/compare ").strip().split()
                if len(parts) != 2:
                    print("\nUsage: /compare <topic1> <topic2>")
                    continue
                topic1, topic2 = parts
                prompt_msgs = await load_prompt_messages(
                    session, "compare_topics", {"topic1": topic1, "topic2": topic2}
                )
                messages.extend(prompt_msgs)
                response = await run_agent_loop(session, ollama_tools, messages)
                print("\n" + response)
                continue
            
            messages.append({"role": "user", "content": query})
            response = await run_agent_loop(session, ollama_tools, messages)
            print("\n" + response)
        except Exception as e:
            print(f"\nError: {e}")
            
async def main():
    # Connect to the MCP server via standard I/O (stdio)
    server_params = StdioServerParameters(
        command="uv", 
        args=["run", "mcp_server.py"], 
        env=None
    )

    async with stdio_client(server_params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            print("Successfully connected to MCP Server!")
            await chat_loop(session)

if __name__ == "__main__":
    asyncio.run(main())
