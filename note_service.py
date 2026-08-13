import os
import json
from pathlib import Path

note_directory = Path("./notes")  # Directory where notes are stored

def fetch_file_details(file_name : str) -> dict:
    """Fetch details of a file given its name."""
    # Placeholder implementation; replace with actual logic to fetch file details
    file_path = note_directory / f"{file_name}.md"
    if not file_path.exists():
        raise FileNotFoundError(f"File '{file_name}' not found.")

    with open(file_path, 'r') as file:
        content = file.read()
    return {
        "file_name": file_name,
        "content": content,
    }
    
def find_notes_by_keyword(keyword: str) -> list:
    """Find notes containing a specific keyword."""
    matching_notes = []
    for note_file in note_directory.glob("*.md"):
        with open(note_file, 'r') as file:
            content = file.read()
            if keyword.lower() in content.lower():
                matching_notes.append(note_file.stem)
    return matching_notes

def index_notes() -> list[str]:
    """Index all notes and return their keys."""
    note_keys = [note_file.stem for note_file in note_directory.glob("*.md")]
    return note_keys