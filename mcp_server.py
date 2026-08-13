import json

from mcp.server import MCPServer
from mcp.server.mcpserver.prompts.base import UserMessage

from note_service import fetch_file_details, find_notes_by_keyword, index_notes

mcp = MCPServer("NotesMCP", log_level = "ERROR")

@mcp.tool(
    name = "get_note",
    description = "Get a note by its key.",
)
def get_note(key: str) -> str:
    """Get a note by its key."""
    try:
        note_details = fetch_file_details(key)
        return note_details["content"][0:200] # Return the first 200 characters of the note content
    except FileNotFoundError:
        return f"Note with key '{key}' not found."
    
@mcp.tool(
    name = "search_notes",
    description = "Search for notes containing a specific keyword.",
)
def search_notes(keyword: str) -> list:
    """Search for notes containing a specific keyword."""
    finding_notes = find_notes_by_keyword(keyword)
    if not finding_notes:
        raise ValueError(f"No notes found containing the keyword '{keyword}'.") 
    return finding_notes

@mcp.resource("notes://index", mime_type = "application/json")
def file_index() -> str:
    """Index all notes and return their keys."""
    return json.dumps(list(index_notes()))

@mcp.resource("notes://{key}", mime_type = "text/plain")
def get_note_resource(key: str) -> str:
    """Get a note by its key as a resource."""
    try:
        note_details = fetch_file_details(key)
        return note_details["content"][0:200] # Return the first 200 characters of the note content
    except FileNotFoundError:
        raise ValueError(f"Note with key '{key}' not found.")

@mcp.prompt(
    name = "summarize_note",
    description = "Summarize a note by its key.",
)
def summarize_note(key: str):
    """Summarize a given note by its key."""
    prompt = f"""
    Your goal is to summarize the given document while keeping the key points intact.
    
    The id of the note is
    <note_id>
    {key}
    </note_id>
    
    Focus only on the central theme and major supporting points. Leave out minor details, repetitive phrases, and deep analysis.
    Use the 'get_note' tool to retrieve the notes of a topic. After the note is edited, return the summary in a concise and clear manner. The summary should be no longer than 200 words.
    """
    return UserMessage(prompt)
    
@mcp.prompt(
    name = "compare_topics",
    description = "Compare two topics and provide a summary of their similarities and differences.",
)
def compare_topics(topic1: str, topic2: str):
    """Compare two topics and provide a summary of their similarities and differences."""
    prompt = f"""
    Your goal is to compare the two given topics and provide a summary of their similarities and differences.
    
    The first topic is
    <topic1>
    {topic1}
    </topic1>
    
    The second topic is
    <topic2>
    {topic2}
    </topic2>
    
    Focus on the key points, major supporting arguments, and any notable distinctions between the two topics. Leave out minor details, repetitive phrases, and deep analysis.
    Use the 'get_note' tool to retrieve the notes of a topic. After the notes are edited, return the comparison in a concise and clear manner. The comparison should be no longer than 300 words.
    """
    return UserMessage(prompt)

if __name__ == "__main__":
    mcp.run(transport="stdio")
