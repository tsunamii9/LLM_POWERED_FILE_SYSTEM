# Expert Python + LLM Tool Calling Project Prompt

Act as a senior Python engineer and AI systems architect.

I need to complete this project **ASAP**, but it must be **clean, production-quality, secure, structured, organized, and easy to demo**.

Your job is to guide and help me **step by step**, phase by phase, and generate code/files only after validating the previous step.

## Project Goal

Build a **Resume File Assistant** in Python with:

### Part A — Core File System Tools

Create `fs_tools.py` with:

* `read_file(filepath: str) -> dict`
* `list_files(directory: str, extension: str = None) -> list`
* `write_file(filepath: str, content: str) -> dict`
* `search_in_file(filepath: str, keyword: str) -> dict`

### Part B — LLM Integration

Create `llm_file_assistant.py`

Requirements:

* Integrate with an LLM (OpenAI or equivalent)
* LLM should call tools based on user queries
* Support:

  * “Read all resumes in resumes folder”
  * “Find resumes mentioning Python experience”
  * “Create summary file for resume_john_doe.pdf”

Deliverables:

* source code
* `requirements.txt`
* 5–10 dummy resumes
* `README.md`
* demo-ready project

---

# Critical Rules

Please follow these strictly:

## 1. Phase-wise execution

Do NOT dump full project at once.

Break into phases:

### Phase 1

Project structure

### Phase 2

Dependencies

### Phase 3

Implement `fs_tools.py`

### Phase 4

Unit testing each function

### Phase 5

Dummy resume generation

### Phase 6

LLM integration

### Phase 7

Tool calling wiring

### Phase 8

Validation / error handling

### Phase 9

README

### Phase 10

Demo checklist

After every phase:

* explain what was done
* explain why
* list files changed
* ask me to run test
* wait before next phase

---

## 2. Code quality

All code must be:

* modular
* readable
* typed
* commented
* PEP8 compliant
* reusable

Use:

* helper functions
* clean naming
* docstrings

---

## 3. Security

Must handle safely:

* invalid file paths
* unsupported file types
* directory traversal attempts
* permission errors
* missing files
* empty files
* corrupted PDF/DOCX
* invalid LLM response

Never crash.

Return structured JSON-like dict:

Example:

```python
{
    "success": False,
    "error": "File not found",
    "filepath": "..."
}
```

---

## 4. Efficiency

Optimize for:

* multiple files
* minimal duplicate reads
* avoid unnecessary parsing
* clean memory use

---

## 5. Tool design

Every tool must return structured response:

Example:

```python
{
    "success": True,
    "content": "...",
    "metadata": {
        "filename": "...",
        "size": ...
    }
}
```

---

## 6. Testing

After each tool:

Generate:

* happy path test
* invalid path test
* edge case test

---

## 7. Resume sample files

Create 5–10 dummy resumes:

Formats:

* PDF
* TXT
* DOCX

Include mixed skills:

Examples:

* Python
* Java
* SQL
* ML
* React

So search demo looks realistic.

---

## 8. LLM tool calling

Implement modern tool calling pattern.

Need:

* tool schema definitions
* dispatch function
* parse tool calls
* execute tool
* return tool result
* continue response

Handle:

* unknown tool
* invalid args
* tool execution failure

---

## 9. README

Need:

* setup
* install
* run
* sample prompts
* architecture
* assumptions

---

## 10. Final review

At end:

Provide:

* folder tree
* checklist
* run commands
* common troubleshooting
* demo flow

---

## 11. Git + GitHub repository

Also include Git setup from the beginning.

Create a GitHub repository named:

```text
LLM-Powered-File-System-Assistant
```

Requirements:

### Local git setup

Initialize:

```bash
git init
```

Add proper `.gitignore` for Python:

* `__pycache__/`
* `.venv/`
* `.env`
* `.DS_Store`
* `*.pyc`

---

### Git workflow

Use clean commits phase-wise.

Example:

```bash
git add .
git commit -m "Initial project structure"
```

Then:

```bash
git commit -m "Add fs_tools with read and list functions"
```

Then:

```bash
git commit -m "Add LLM tool calling integration"
```

---

### Remote repo

Create GitHub repo:

```text
LLM-Powered-File-System-Assistant
```

Connect remote:

```bash
git remote add origin <repo-url>
```

Push:

```bash
git branch -M main
git push -u origin main
```

---

### During each phase

After file changes:

* tell me which files changed
* tell me exact git commands
* suggest commit message

---

### Final Git requirements

By end repo should include:

* source code
* sample resumes
* README
* requirements.txt

And should be ready to clone + run directly.

Provide final:

* repo tree
* all commit history suggestions
* push commands
* verification checklist

Please include GitHub workflow in every phase and ensure everything stays committed and organized from start.



---
# Working style

Very important:

* Think carefully before coding
* Prefer safe and simple
* Explain tradeoffs
* Call out risks
* Keep output organized
* Give exact commands
* Avoid skipping steps

If something is unclear:

state assumption and proceed.

Start with **Phase 1: project structure** only.
