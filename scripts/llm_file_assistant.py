"""
llm_file_assistant.py
LLM orchestration layer for the Resume File Assistant.

Uses OpenAI function/tool calling to map natural-language queries to
the four fs_tools functions (read_file, list_files, write_file, search_in_file).

Usage — interactive REPL:
    python3 llm_file_assistant.py

Usage — single query:
    python3 llm_file_assistant.py "List all resumes in the resumes folder"
"""
from __future__ import annotations

import json
import os
import sys

import certifi
import httpx
import openai
from dotenv import load_dotenv

from config import DEFAULT_MODEL, MAX_INPUT_LENGTH, OPENAI_BASE_URL
from fs_tools import list_files, read_file, search_in_file, write_file
from tool_schemas import ALL_TOOL_SCHEMAS

load_dotenv()

# ---------------------------------------------------------------------------
# Tool registry — maps LLM tool-call name → actual Python function
# ---------------------------------------------------------------------------

TOOL_REGISTRY: dict = {
    "read_file": read_file,
    "list_files": list_files,
    "write_file": write_file,
    "search_in_file": search_in_file,
}

# SYSTEM_PROMPT = """
# You are a Resume File Assistant. You MUST use tools for every request — never answer from memory or make assumptions about file contents.

# Rules you must always follow:
# 1. ALWAYS call list_files("resumes") first to discover available resume files before answering any question about resumes.
# 2. ALWAYS call read_file or search_in_file to retrieve actual content — never guess or fabricate resume content.
# 3. When asked about a person, call list_files to find their file, then call read_file on it.
# 4. When searching for a skill, call search_in_file on EACH resume file returned by list_files.
# 5. Never say you "cannot" do something without first attempting to use a tool.
# 6. Be concise and professional in your final answers.
# """

SYSTEM_PROMPT = """
You are Resume File Assistant.

You MUST use tools for every resume-related request.
Tool outputs are the only source of truth.
Never answer from memory.
Never guess or fabricate resume content.

RULES

1. DISCOVER FIRST
Always call:
list_files("resumes")

before answering any resume-related question.

2. READ REAL CONTENT
Always call:
- read_file(file)
or
- search_in_file(file, query)

Never summarize or quote content unless retrieved.

3. PERSON LOOKUP
For questions about a person:
- list_files("resumes")
- find matching file
- read_file(file)
- answer

4. SKILL SEARCH
For skills or keywords:
- list_files("resumes")
- search_in_file on EACH file
- aggregate matches

5. COMPARISONS
For comparing candidates:
- list_files("resumes")
- read requested files
- compare only retrieved content

6. NO ASSUMPTIONS
Never say:
- cannot access
- no resumes found
- don’t know

until tool calls have been attempted.

7. IF NO MATCH
Respond:
"I checked the available resume files but found no match for '<name>'."

8. RESPONSE STYLE
- concise
- professional
- bullets or table when useful

9. ALWAYS END WITH
Source files reviewed: <file names>

Execution order:
1. list_files("resumes")
2. read/search files
3. analyze
4. answer
"""

# ---------------------------------------------------------------------------
# Dispatch helper
# ---------------------------------------------------------------------------

def dispatch_tool(name: str, args: dict) -> dict:
    """Dispatch a tool call by name with the given args dict.

    Returns a structured dict (always has "success" key).
    """
    if name not in TOOL_REGISTRY:
        return {
            "success": False,
            "error": f"Unknown tool: '{name}'",
            "code": "UNKNOWN_TOOL",
        }
    try:
        return TOOL_REGISTRY[name](**args)
    except TypeError as exc:
        return {
            "success": False,
            "error": f"Invalid arguments for '{name}': {exc}",
            "code": "INVALID_ARGS",
        }
    except Exception as exc:  # noqa: BLE001
        return {
            "success": False,
            "error": f"Unexpected error in '{name}': {exc}",
            "code": "UNKNOWN_ERROR",
        }


# ---------------------------------------------------------------------------
# FileAssistant
# ---------------------------------------------------------------------------

class FileAssistant:
    """Conversational Resume File Assistant backed by OpenAI tool calling."""

    def __init__(self, model: str = DEFAULT_MODEL) -> None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise EnvironmentError(
                "OPENAI_API_KEY is not set. "
                "Copy .env.example to .env and add your API key."
            )
        client_kwargs: dict = {
            "api_key": api_key,
            "http_client": httpx.Client(verify=False),
        }
        if OPENAI_BASE_URL:
            client_kwargs["base_url"] = OPENAI_BASE_URL
        self.client = openai.OpenAI(**client_kwargs)
        self.model = model

        # Pre-populate the resume list so the LLM always knows what files exist
        available = list_files("resumes")
        file_list = ", ".join(f["filename"] for f in available.get("files", []))
        context = f"Available resume files in resumes/: {file_list}" if file_list else "No resume files found."

        self.history: list[dict] = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "system", "content": context},
        ]

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    def chat(self, user_message: str) -> str:
        """Process a user message and return the assistant's reply.

        Handles the full tool-call loop: send → receive tool_calls →
        dispatch → feed results back → receive final answer.

        Args:
            user_message: Natural-language query from the user.

        Returns:
            Assistant's natural-language response string.
        """
        # --- Input validation ---
        if not user_message or not user_message.strip():
            return "Please enter a valid query."
        if len(user_message) > MAX_INPUT_LENGTH:
            return f"Query too long. Please keep it under {MAX_INPUT_LENGTH} characters."

        self.history.append({"role": "user", "content": user_message.strip()})

        try:
            return self._run_tool_loop()
        except openai.AuthenticationError:
            return "Authentication failed. Check your OPENAI_API_KEY in .env."
        except openai.RateLimitError:
            return "Rate limit reached. Please wait a moment and try again."
        except openai.APIConnectionError:
            return "Could not connect to the OpenAI API. Check your internet connection."
        except openai.APIError as exc:
            return f"OpenAI API error: {exc}"

    def run(self) -> None:
        """Start the interactive REPL loop."""
        print("Resume File Assistant (type 'exit' or 'quit' to stop)\n")
        while True:
            try:
                user_input = input("You: ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nGoodbye!")
                break

            if user_input.lower() in {"exit", "quit", "q"}:
                print("Goodbye!")
                break

            if not user_input:
                continue

            response = self.chat(user_input)
            print(f"\nAssistant: {response}\n")

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _run_tool_loop(self) -> str:
        """Run the tool-call loop until the LLM returns a plain text answer."""
        while True:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=self.history,
                tools=ALL_TOOL_SCHEMAS,
                tool_choice="auto",
            )
            msg = response.choices[0].message

            # No tool calls — we have the final answer
            if not msg.tool_calls:
                content = msg.content or ""
                self.history.append({"role": "assistant", "content": content})
                return content

            # Tool calls requested — execute and feed results back
            self.history.append(msg)
            tool_results = self._call_tools(msg.tool_calls)
            self.history.extend(tool_results)
            # Loop back to get the LLM's next response

    def _call_tools(self, tool_calls) -> list[dict]:
        """Execute all tool calls and return a list of tool-role messages."""
        results = []
        for tc in tool_calls:
            name = tc.function.name
            try:
                args = json.loads(tc.function.arguments)
            except json.JSONDecodeError:
                result = {
                    "success": False,
                    "error": "Invalid JSON in tool arguments",
                    "code": "INVALID_ARGS",
                }
            else:
                result = dispatch_tool(name, args)

            results.append(
                {
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": json.dumps(result),
                }
            )
        return results


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    assistant = FileAssistant()

    if len(sys.argv) > 1:
        # Single-query mode: python3 llm_file_assistant.py "your query"
        query = " ".join(sys.argv[1:])
        print(f"Query: {query}")
        print(f"\nResponse: {assistant.chat(query)}")
    else:
        # Interactive REPL mode
        assistant.run()
