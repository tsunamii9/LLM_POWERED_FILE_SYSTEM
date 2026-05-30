"""
tool_schemas.py
OpenAI JSON Schema definitions for all four fs_tools functions.
Used by FileAssistant to tell the LLM which tools are available and
what arguments each expects.
"""
from __future__ import annotations

READ_FILE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "read_file",
        "description": (
            "Read the full text content of a file. "
            "Supports .txt, .pdf, and .docx formats. "
            "Returns file content plus metadata (filename, size, extension, modified)."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "filepath": {
                    "type": "string",
                    "description": (
                        "Path to the file relative to the project root. "
                        "Example: 'resumes/resume_alice_johnson.txt'"
                    ),
                }
            },
            "required": ["filepath"],
        },
    },
}

LIST_FILES_SCHEMA = {
    "type": "function",
    "function": {
        "name": "list_files",
        "description": (
            "List files in a directory, optionally filtered by extension. "
            "Returns filenames, relative paths, sizes, and extensions."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "directory": {
                    "type": "string",
                    "description": (
                        "Path to the directory relative to the project root. "
                        "Example: 'resumes'"
                    ),
                },
                "extension": {
                    "type": "string",
                    "description": (
                        "Optional file extension filter (e.g. '.pdf', '.txt', '.docx'). "
                        "When omitted, all files are returned."
                    ),
                },
            },
            "required": ["directory"],
        },
    },
}

WRITE_FILE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "write_file",
        "description": (
            "Write text content to a file. Creates parent directories if needed. "
            "Supports .txt and .md output files only. "
            "Use this to save summaries or notes about resumes to the outputs/ directory."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "filepath": {
                    "type": "string",
                    "description": (
                        "Destination path relative to the project root. "
                        "Example: 'outputs/summary_alice.txt'"
                    ),
                },
                "content": {
                    "type": "string",
                    "description": "Text content to write to the file.",
                },
            },
            "required": ["filepath", "content"],
        },
    },
}

SEARCH_IN_FILE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "search_in_file",
        "description": (
            "Search for a keyword inside a single file (case-insensitive). "
            "Returns all matching lines with their line numbers. "
            "Supports .txt, .pdf, and .docx files."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "filepath": {
                    "type": "string",
                    "description": (
                        "Path to the file relative to the project root. "
                        "Example: 'resumes/resume_alice_johnson.txt'"
                    ),
                },
                "keyword": {
                    "type": "string",
                    "description": "Keyword or phrase to search for (case-insensitive).",
                },
            },
            "required": ["filepath", "keyword"],
        },
    },
}

ALL_TOOL_SCHEMAS: list[dict] = [
    READ_FILE_SCHEMA,
    LIST_FILES_SCHEMA,
    WRITE_FILE_SCHEMA,
    SEARCH_IN_FILE_SCHEMA,
]
