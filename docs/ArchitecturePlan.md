# ArchitecturePlan.md
## LLM-Powered File System Assistant — System Architecture

> **Document Version:** 1.0  
> **Related Docs:** [RequirementPlan.md](./RequirementPlan.md) | [ImplementationPlan.md](./ImplementationPlan.md) | [ExecutionPlan.md](./ExecutionPlan.md)

---

## 1. Architecture Overview

The system is a **single-process Python application** following a **layered architecture** with a clear separation between:
1. **User Interface Layer** — CLI interaction loop
2. **Orchestration Layer** — LLM conversation management & tool dispatch
3. **Tool Layer** — File system operations
4. **Infrastructure Layer** — Configuration, logging, security

```
┌─────────────────────────────────────────────────────────────┐
│                        USER (CLI)                           │
│              Natural language query input                   │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│              ORCHESTRATION LAYER                            │
│            llm_file_assistant.py                            │
│                                                             │
│  ┌─────────────────┐    ┌──────────────────────────────┐   │
│  │  FileAssistant  │───▶│  OpenAI API (GPT-4o)         │   │
│  │  .chat()        │◀───│  Tool calling enabled        │   │
│  │  .run()         │    └──────────────────────────────┘   │
│  └────────┬────────┘                                        │
│           │ tool_calls                                      │
│  ┌────────▼────────┐                                        │
│  │ Tool Dispatcher │  dispatch_tool(name, args)             │
│  │ TOOL_REGISTRY   │                                        │
│  └────────┬────────┘                                        │
└───────────┼─────────────────────────────────────────────────┘
            │
┌───────────▼─────────────────────────────────────────────────┐
│                    TOOL LAYER                               │
│                   fs_tools.py                               │
│                                                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │  read_file() │  │ list_files() │  │   write_file()   │  │
│  └──────────────┘  └──────────────┘  └──────────────────┘  │
│  ┌──────────────────────────────┐                           │
│  │    search_in_file()          │                           │
│  └──────────────────────────────┘                           │
│                                                             │
│  All functions guarded by:                                  │
│  validate_path() → BASE_DIR check + extension whitelist    │
└───────────┬─────────────────────────────────────────────────┘
            │
┌───────────▼─────────────────────────────────────────────────┐
│                 INFRASTRUCTURE LAYER                        │
│                                                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │  config.py   │  │   .env       │  │  tool_schemas.py │  │
│  │  BASE_DIR    │  │  API_KEY     │  │  JSON Schemas    │  │
│  │  ERROR_CODES │  │  MODEL_NAME  │  │  for all 4 tools │  │
│  └──────────────┘  └──────────────┘  └──────────────────┘  │
└─────────────────────────────────────────────────────────────┘
            │
┌───────────▼─────────────────────────────────────────────────┐
│                   FILE SYSTEM (Local)                       │
│                                                             │
│  resumes/       → Input: resume files (.txt, .pdf, .docx)  │
│  outputs/       → Output: generated summaries              │
│  logs/          → Runtime logs (gitignored)                │
└─────────────────────────────────────────────────────────────┘
```

---

## 2. Component Descriptions

### 2.1 `fs_tools.py` — Tool Layer

| Component | Type | Responsibility |
|-----------|------|---------------|
| `read_file()` | Public function | Reads .txt/.pdf/.docx, returns content + metadata |
| `list_files()` | Public function | Lists directory contents with optional extension filter |
| `write_file()` | Public function | Writes string content to file, creates parent dirs |
| `search_in_file()` | Public function | Keyword search with case-insensitive match, returns line matches |
| `validate_path()` | Private helper | Resolves path, enforces BASE_DIR boundary, checks extension |
| `_read_txt()` | Private helper | Reads plain text file |
| `_read_pdf()` | Private helper | Extracts text from PDF using pdfplumber |
| `_read_docx()` | Private helper | Extracts text from DOCX using python-docx |
| `_build_success()` | Private helper | Constructs standard success response dict |
| `_build_error()` | Private helper | Constructs standard error response dict |

### 2.2 `llm_file_assistant.py` — Orchestration Layer

| Component | Type | Responsibility |
|-----------|------|---------------|
| `FileAssistant` | Class | Manages conversation history and LLM lifecycle |
| `FileAssistant.__init__()` | Constructor | Loads config, initializes OpenAI client, conversation history |
| `FileAssistant.chat()` | Public method | Single message → LLM response with tool calling loop |
| `FileAssistant._call_tools()` | Private method | Iterates tool_calls, dispatches each, collects results |
| `FileAssistant.run()` | Public method | Interactive REPL loop (reads stdin, calls chat, prints response) |
| `dispatch_tool()` | Module function | Looks up tool in TOOL_REGISTRY and executes it |
| `TOOL_REGISTRY` | Dict | Maps tool names to fs_tools functions |

### 2.3 `tool_schemas.py` — Schema Definitions

- Defines OpenAI-compatible JSON Schema for all 4 tools
- Used to populate the `tools` parameter in `openai.chat.completions.create()`
- Schemas enforce argument types and required fields

### 2.4 `config.py` — Configuration & Constants

```python
BASE_DIR          # Absolute path to project root (enforces path safety)
ALLOWED_EXTENSIONS  # {'.txt', '.pdf', '.docx'}
DEFAULT_MODEL     # "gpt-4o"
MAX_TOKENS        # 4096
LOG_LEVEL         # "INFO"
ErrorCode         # Enum-like class with all error code constants
```

---

## 3. Data Flow

### 3.1 Normal Query Flow

```
User Input
    │
    ▼
FileAssistant.chat(user_message)
    │
    ├─ Append to conversation_history as "user" role
    │
    ▼
openai.chat.completions.create(
    model=DEFAULT_MODEL,
    messages=conversation_history,
    tools=TOOL_SCHEMAS
)
    │
    ├─ Response has tool_calls? ──YES──▶ _call_tools(tool_calls)
    │                                         │
    │                           ┌─────────────┤
    │                           │  For each tool_call:
    │                           │    1. Parse name + arguments (JSON)
    │                           │    2. dispatch_tool(name, args)
    │                           │       → TOOL_REGISTRY[name](**args)
    │                           │       → fs_tools function executes
    │                           │    3. Append result to messages
    │                           │       as "tool" role message
    │                           └─────────────┤
    │                                         ▼
    │                        openai.chat.completions.create (again)
    │                        (with tool results in messages)
    │                                         │
    └─ No tool_calls ◀───────────────────────┘
    │
    ▼
Extract assistant message content
    │
    ▼
Append to conversation_history as "assistant" role
    │
    ▼
Return final response string to user
```

### 3.2 Error Flow

```
Any error at any layer
    │
    ▼
Structured error dict returned:
{
    "success": False,
    "error": "<message>",
    "code": "<ERROR_CODE>",
    ...
}
    │
    ├─ Tool layer: returned as tool result to LLM
    │  LLM generates user-friendly explanation
    │
    └─ Orchestration layer: caught, logged, returned as plain error message
```

---

## 4. File Structure

```
LLM_POWERED_FILE_SYSTEM/
│
├── fs_tools.py               # Tool Layer: 4 file system functions
├── llm_file_assistant.py     # Orchestration Layer: LLM + tool dispatch
├── tool_schemas.py           # JSON Schemas for OpenAI tool calling
├── config.py                 # App config, constants, error codes
│
├── resumes/                  # Input data: 10 dummy resume files
│   ├── resume_alice_johnson.txt
│   ├── resume_bob_smith.docx
│   ├── resume_carol_white.pdf
│   └── ... (7 more)
│
├── outputs/                  # Generated output files (gitignored)
│   └── summary_*.txt
│
├── tests/                    # Unit tests
│   ├── __init__.py
│   ├── test_fs_tools.py      # Tests for all fs_tools functions
│   ├── test_dispatcher.py    # Tests for tool dispatch logic
│   └── fixtures/             # Small test files (.txt, .pdf, .docx)
│
├── logs/                     # Runtime logs (gitignored)
│
├── .env                      # Local only — API keys (gitignored)
├── .env.example              # Committed template
├── .gitignore                # Python + project gitignore
├── requirements.txt          # Pinned dependencies
└── README.md                 # Full documentation
```

---

## 5. Security Architecture

### 5.1 Path Security (Defense-in-Depth)

```
User/LLM provides filepath
        │
        ▼
Step 1: Reject null/empty filepath
        │
        ▼
Step 2: Path(filepath).resolve() → absolute path
        │
        ▼
Step 3: Check resolved path starts with BASE_DIR
        │  → FAIL: return PATH_TRAVERSAL_DETECTED error
        ▼
Step 4: Check file extension in ALLOWED_EXTENSIONS
        │  → FAIL: return UNSUPPORTED_FORMAT error
        ▼
Step 5: Check path.exists()
        │  → FAIL: return FILE_NOT_FOUND error
        ▼
Proceed with file operation ✅
```

### 5.2 Threat Model

| Threat | Attack Vector | Mitigation |
|--------|--------------|------------|
| Path Traversal | `../../etc/passwd` | `resolve()` + `BASE_DIR` prefix check |
| Code Injection | Malicious file content | Never `eval()` file content; treat as string only |
| API Key Exposure | Committed `.env` | `.gitignore` + `.env.example` pattern |
| Prompt Injection | Crafted user input | Input length cap; sanitize before LLM |
| Denial of Service | Huge file read | File size check before reading |
| Corrupted Files | Malformed PDF/DOCX | Try/except around all parsers |
| Unauthorized Write | Write to system paths | `BASE_DIR` boundary enforced on write_file too |
| LLM Response Tampering | Invalid tool call JSON | Validate `name` in TOOL_REGISTRY before dispatch |

### 5.3 Secrets Management

```
Developer creates:    .env (local, gitignored)
                      OPENAI_API_KEY=sk-...

Code loads:           python-dotenv: load_dotenv()
                      os.getenv("OPENAI_API_KEY")

Repository contains:  .env.example (template, committed)
                      OPENAI_API_KEY=your-key-here
```

**Never** pass API key as CLI argument (visible in `ps aux`).

---

## 6. LLM Tool Calling Protocol

### 6.1 Tool Schema Contract (OpenAI format)

```json
{
    "type": "function",
    "function": {
        "name": "read_file",
        "description": "Read the full content of a file. Supports .txt, .pdf, .docx formats.",
        "parameters": {
            "type": "object",
            "properties": {
                "filepath": {
                    "type": "string",
                    "description": "Relative path to the file from project root, e.g. 'resumes/resume_alice.txt'"
                }
            },
            "required": ["filepath"]
        }
    }
}
```

### 6.2 Tool Calling Sequence (OpenAI Protocol)

```
Round 1:
  messages: [{"role": "user", "content": "..."}]
  tools: [read_file, list_files, write_file, search_in_file]
  
  Response: {"role": "assistant", "tool_calls": [{"id": "call_abc", "function": {"name": "list_files", "arguments": "{\"directory\": \"resumes\"}"}}]}

Round 2 (after executing tool):
  messages: [
    {"role": "user", "content": "..."},
    {"role": "assistant", "tool_calls": [...]},
    {"role": "tool", "tool_call_id": "call_abc", "content": "{\"success\": true, \"files\": [...]}"}
  ]
  
  Response: {"role": "assistant", "content": "I found 10 resumes in the folder: ..."}
```

---

## 7. Technology Stack

| Component | Technology | Version |
|-----------|-----------|---------|
| Language | Python | 3.9+ |
| LLM API | OpenAI | `openai>=1.0.0` |
| LLM Model | GPT-4o (default) | — |
| PDF Parsing | pdfplumber | `>=0.10.0` |
| DOCX Parsing | python-docx | `>=0.8.11` |
| Env Loading | python-dotenv | `>=1.0.0` |
| Testing | pytest + pytest-mock | `>=7.4.0` |
| Version Control | Git + GitHub | — |

---

## 8. Identified Vulnerabilities & Resolutions

> Reviewed from `RequirementPlan.md` (NFR-06 through NFR-14) and `ImplementationPlan.md` Phase 8

| # | Vulnerability | Severity | Resolution |
|---|--------------|----------|-----------|
| V-01 | **Path traversal via `..`** | 🔴 Critical | `Path.resolve()` + `BASE_DIR` prefix assertion in `validate_path()` |
| V-02 | **API key hardcoded** | 🔴 Critical | Enforce `.env` only; add pre-commit hook note in README |
| V-03 | **Unsupported file type execution** | 🟠 High | Extension whitelist before any file I/O |
| V-04 | **Corrupted PDF/DOCX crash** | 🟠 High | Try/except around all parsers; return PARSE_ERROR |
| V-05 | **Unknown tool name dispatched** | 🟠 High | `TOOL_REGISTRY` membership check before `dispatch_tool()` |
| V-06 | **Invalid JSON in tool args** | 🟠 High | `json.loads()` in try/except; return INVALID_ARGS on failure |
| V-07 | **Empty file read** | 🟡 Medium | Post-read check: if `content.strip() == ""`, set warning flag |
| V-08 | **Write outside project boundary** | 🔴 Critical | Same `validate_path()` applied to `write_file` destination |
| V-09 | **Prompt injection** | 🟠 High | Cap input at 4000 chars; never `eval()`; treat all LLM output as data |
| V-10 | **LLM API rate limit / auth failure** | 🟡 Medium | Catch `openai.RateLimitError`, `openai.AuthenticationError`; friendly message |
| V-11 | **Large file memory exhaustion** | 🟡 Medium | File size check before reading; warn if > 10MB |
| V-12 | **Directory traversal in list_files** | 🔴 Critical | `validate_path()` applied to directory arg too |

---

## 9. Scalability & Extension Points

| Extension | How to Add |
|-----------|-----------|
| New file format (e.g., `.csv`) | Add to `ALLOWED_EXTENSIONS`; add `_read_csv()` helper; register in `read_file` dispatcher |
| New LLM provider (Azure, Ollama) | Abstract `LLMClient` class; swap implementation in `FileAssistant.__init__()` |
| REST API | Wrap `FileAssistant.chat()` in FastAPI endpoint |
| Async support | Convert `read_file`, `list_files` to `async def`; use `asyncio` in assistant |
| Caching | Add `functools.lru_cache` on `read_file` with path as key |

---

*← See [ImplementationPlan.md](./ImplementationPlan.md) for phases | See [ExecutionPlan.md](./ExecutionPlan.md) for step-by-step commands →*
