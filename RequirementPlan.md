# RequirementPlan.md
## LLM-Powered File System Assistant — Resume File Assistant

> **Document Version:** 1.0  
> **Source:** `project_context.md`  
> **Related Docs:** [ImplementationPlan.md](./ImplementationPlan.md) | [ArchitecturePlan.md](./ArchitecturePlan.md) | [ExecutionPlan.md](./ExecutionPlan.md)

---

## 1. Project Overview

Build a **Resume File Assistant** — a Python-based intelligent agent that combines file system operations with LLM (Large Language Model) tool calling to enable natural-language interaction with resume files stored on disk.

---

## 2. Stakeholders & Roles

| Role | Responsibility |
|------|---------------|
| Developer | Build, test, and maintain all code |
| End User | Interact via natural language prompts |
| LLM (OpenAI/equivalent) | Parse intent and dispatch tool calls |

---

## 3. Functional Requirements

### 3.1 File System Tools (`fs_tools.py`)

| ID | Requirement | Function |
|----|-------------|----------|
| FR-01 | Read content of a file (PDF, TXT, DOCX) | `read_file(filepath: str) -> dict` |
| FR-02 | List files in a directory, optionally filtered by extension | `list_files(directory: str, extension: str = None) -> list` |
| FR-03 | Write string content to a file at given path | `write_file(filepath: str, content: str) -> dict` |
| FR-04 | Search for a keyword inside a file and return matching lines | `search_in_file(filepath: str, keyword: str) -> dict` |

#### FR-01 — `read_file`
- Must support `.txt`, `.pdf`, `.docx`
- Return file content as string in structured response
- Include metadata: filename, size, extension, modified timestamp
- Gracefully handle corrupted PDF/DOCX

#### FR-02 — `list_files`
- List all files in a given directory
- Optional filter by file extension (e.g., `.pdf`, `.txt`, `.docx`)
- Return file names, relative paths, sizes
- Handle non-existent directories

#### FR-03 — `write_file`
- Write text content to a file
- Create parent directories if they don't exist
- Return success/failure with metadata
- Prevent writing outside allowed base directory (path traversal guard)

#### FR-04 — `search_in_file`
- Case-insensitive keyword search within file content
- Return matching lines with line numbers
- Support all three file formats
- Return count of matches found

---

### 3.2 LLM Integration (`llm_file_assistant.py`)

| ID | Requirement |
|----|-------------|
| FR-05 | Integrate with OpenAI (or compatible API) for chat completions with tool calling |
| FR-06 | Define tool schemas (JSON Schema format) for all four `fs_tools` functions |
| FR-07 | Parse LLM tool call responses and dispatch to correct tool |
| FR-08 | Feed tool results back to LLM for final natural-language response |
| FR-09 | Support interactive query loop (REPL-style or single-shot) |

#### Supported Natural Language Queries
- `"Read all resumes in the resumes folder"`
- `"Find resumes mentioning Python experience"`
- `"Create a summary file for resume_john_doe.pdf"`
- `"List all PDF resumes available"`
- `"Which resumes mention Java or Spring Boot?"`

---

### 3.3 Sample Data (`resumes/`)

| ID | Requirement |
|----|-------------|
| FR-10 | Provide 5–10 dummy resume files in mixed formats (.txt, .pdf, .docx) |
| FR-11 | Resumes must contain diverse skill sets: Python, Java, SQL, ML, React, etc. |
| FR-12 | File names must follow convention: `resume_<firstname>_<lastname>.<ext>` |

---

### 3.4 Project Deliverables

| ID | Deliverable |
|----|-------------|
| FR-13 | `fs_tools.py` — core file system tool functions |
| FR-14 | `llm_file_assistant.py` — LLM orchestration layer |
| FR-15 | `requirements.txt` — all Python dependencies pinned |
| FR-16 | `README.md` — setup, install, run, sample prompts, architecture |
| FR-17 | 5–10 dummy resume files in `resumes/` directory |
| FR-18 | Unit tests in `tests/` directory |
| FR-19 | `.env.example` — environment variable template |
| FR-20 | `.gitignore` — Python-appropriate gitignore |
| FR-21 | GitHub repository: `LLM-Powered-File-System-Assistant` |

---

## 4. Non-Functional Requirements

### 4.1 Code Quality
| ID | Requirement |
|----|-------------|
| NFR-01 | All code must be modular, readable, and PEP8 compliant |
| NFR-02 | All functions must have type annotations |
| NFR-03 | All functions must have docstrings (Google style) |
| NFR-04 | Use helper functions; avoid code duplication |
| NFR-05 | Clean, descriptive naming conventions |

### 4.2 Security
| ID | Threat | Mitigation |
|----|--------|------------|
| NFR-06 | **Path Traversal** | Validate all file paths against an allowed `BASE_DIR`; reject paths with `..` or absolute paths outside scope |
| NFR-07 | **Permission Errors** | Catch `PermissionError`, return structured error dict |
| NFR-08 | **Invalid File Types** | Whitelist allowed extensions; reject unsupported types |
| NFR-09 | **Corrupted Files** | Wrap PDF/DOCX parsing in try/except; return structured error |
| NFR-10 | **Missing Files** | Check file existence before reading; return `{"success": False, "error": "File not found"}` |
| NFR-11 | **Empty Files** | Detect and handle empty files gracefully |
| NFR-12 | **Invalid LLM Response** | Validate tool call JSON structure before dispatching |
| NFR-13 | **API Key Exposure** | Store OpenAI API key in `.env` only; never hardcode |
| NFR-14 | **Prompt Injection** | Sanitize user inputs before passing to LLM |

### 4.3 Error Handling

All tool functions **must never crash**. They must return a structured dict:

```python
# On failure:
{
    "success": False,
    "error": "<human-readable error message>",
    "filepath": "<attempted path>",   # where applicable
    "code": "<ERROR_CODE>"            # e.g., FILE_NOT_FOUND, PERMISSION_DENIED
}

# On success:
{
    "success": True,
    "content": "...",
    "metadata": {
        "filename": "...",
        "size": <int>,
        "extension": "...",
        "modified": "..."
    }
}
```

### 4.4 Performance & Efficiency
| ID | Requirement |
|----|-------------|
| NFR-15 | Avoid re-reading files already parsed in same session |
| NFR-16 | Use streaming or lazy loading for large files |
| NFR-17 | Minimize unnecessary LLM API calls |
| NFR-18 | Avoid holding large file content in memory unnecessarily |

### 4.5 Testing
| ID | Requirement |
|----|-------------|
| NFR-19 | Each tool function must have: happy path test, invalid path test, edge case test |
| NFR-20 | Tests must use `pytest` |
| NFR-21 | Tests must be isolated (no real LLM calls in unit tests — mock OpenAI) |
| NFR-22 | Tests must be repeatable and deterministic |

---

## 5. Constraints

| ID | Constraint |
|----|-----------|
| CON-01 | Python version: **3.9+** |
| CON-02 | LLM provider: **OpenAI API** (GPT-4o or GPT-3.5-turbo with function calling) |
| CON-03 | File formats supported: `.txt`, `.pdf`, `.docx` only |
| CON-04 | All file operations scoped to project `BASE_DIR` |
| CON-05 | GitHub repository must be public and clone-ready |
| CON-06 | No hardcoded secrets anywhere in source code |
| CON-07 | Requires valid `OPENAI_API_KEY` environment variable |

---

## 6. Out of Scope

- Web UI or REST API layer
- Database storage (SQLite, PostgreSQL, etc.)
- User authentication / multi-user support
- Cloud file systems (S3, GCS, etc.)
- Real-time file watching
- Support for formats other than `.txt`, `.pdf`, `.docx`
- Fine-tuning or custom model training

---

## 7. Assumptions

| ID | Assumption |
|----|-----------|
| ASM-01 | OpenAI API key is available and has sufficient quota |
| ASM-02 | Python 3.9+ is installed on the target machine |
| ASM-03 | `pip` is available for dependency installation |
| ASM-04 | Resumes directory is local (not remote/cloud) |
| ASM-05 | Tool is run on Linux/macOS/Windows with standard filesystem |
| ASM-06 | For LLM fallback: if OpenAI is unavailable, a compatible API (e.g., Azure OpenAI, Ollama) may be substituted |

---

## 8. Dependencies (Library Requirements)

| Library | Purpose | Min Version |
|---------|---------|-------------|
| `openai` | LLM API client with tool calling | `>=1.0.0` |
| `PyPDF2` or `pdfplumber` | PDF reading | `>=3.0.0` |
| `python-docx` | DOCX reading | `>=0.8.11` |
| `python-dotenv` | Load `.env` variables | `>=1.0.0` |
| `pytest` | Unit testing | `>=7.0.0` |
| `pytest-mock` | Mocking in tests | `>=3.0.0` |

---

## 9. Acceptance Criteria

The project is **complete** when:

- [ ] All four `fs_tools.py` functions pass happy path, invalid path, and edge case tests
- [ ] LLM correctly dispatches to tools for all sample natural language queries
- [ ] Project runs end-to-end with `python llm_file_assistant.py` after `pip install -r requirements.txt`
- [ ] GitHub repo is live, clone-ready, with all phases committed
- [ ] README explains setup, architecture, and demo flow
- [ ] No secrets in committed code
- [ ] All paths validated against traversal attacks

---

*Generated from `project_context.md` | See [ImplementationPlan.md](./ImplementationPlan.md) for phase-wise execution →*
