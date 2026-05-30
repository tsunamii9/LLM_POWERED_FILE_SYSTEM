"""
fs_tools.py
Core file system tool functions for the LLM-Powered File System Assistant.

Supports .txt, .pdf, and .docx files only. All file operations are scoped
to BASE_DIR to prevent path traversal. Every function returns a structured
dict with a "success" key so callers never need to catch exceptions.
"""
from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path
from typing import Optional

import pdfplumber
from docx import Document

from config import (
    BASE_DIR,
    ALLOWED_EXTENSIONS,
    MAX_FILE_SIZE_MB,
    ErrorCode,
)


# ---------------------------------------------------------------------------
# Response helpers
# ---------------------------------------------------------------------------

def _build_success(data: dict) -> dict:
    """Return a standardised success response."""
    return {"success": True, **data}


def _build_error(error: str, code: str, **kwargs) -> dict:
    """Return a standardised error response."""
    return {"success": False, "error": error, "code": code, **kwargs}


# ---------------------------------------------------------------------------
# Path validation
# ---------------------------------------------------------------------------

def validate_path(
    filepath: str,
    must_exist: bool = True,
    for_write: bool = False,
) -> tuple[bool, Optional[Path], str]:
    """Validate *filepath* against BASE_DIR and the allowed-extension whitelist.

    Args:
        filepath: Relative (or absolute) path to validate.
        must_exist: When True, the resolved path must exist on disk.
        for_write: When True, skip the existence check (file will be created).

    Returns:
        (ok, resolved_path, error_message)
    """
    if not filepath or not filepath.strip():
        return False, None, "Empty filepath provided"

    try:
        resolved: Path = (BASE_DIR / filepath).resolve()
    except Exception:
        return False, None, "Invalid path"

    # --- Path traversal guard ---
    try:
        resolved.relative_to(BASE_DIR)
    except ValueError:
        return False, None, f"Path traversal detected: {filepath}"

    # --- Extension whitelist (only for files, not bare directories) ---
    ext = resolved.suffix.lower()
    if ext and ext not in ALLOWED_EXTENSIONS:
        return False, None, f"Unsupported file format: '{ext}'"

    # --- File-size guard (skip for write operations) ---
    if not for_write and resolved.is_file():
        size_mb = resolved.stat().st_size / (1024 * 1024)
        if size_mb > MAX_FILE_SIZE_MB:
            return (
                False,
                None,
                f"File exceeds {MAX_FILE_SIZE_MB} MB limit ({size_mb:.1f} MB)",
            )

    # --- Existence check ---
    if must_exist and not for_write and not resolved.exists():
        return False, None, f"File not found: {filepath}"

    return True, resolved, ""


# ---------------------------------------------------------------------------
# Text extraction helpers
# ---------------------------------------------------------------------------

def _read_txt(path: Path) -> str:
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        return fh.read()


def _read_pdf(path: Path) -> str:
    texts: list[str] = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                texts.append(text)
    return "\n".join(texts)


def _read_docx(path: Path) -> str:
    doc = Document(path)
    return "\n".join(para.text for para in doc.paragraphs)


def _extract_text(path: Path) -> str:
    """Dispatch to the correct parser based on file extension."""
    ext = path.suffix.lower()
    if ext == ".txt":
        return _read_txt(path)
    if ext == ".pdf":
        return _read_pdf(path)
    if ext == ".docx":
        return _read_docx(path)
    raise ValueError(f"Unsupported extension: {ext}")


def _file_metadata(path: Path) -> dict:
    stat = path.stat()
    return {
        "filename": path.name,
        "size": stat.st_size,
        "extension": path.suffix.lower(),
        "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
    }


# ---------------------------------------------------------------------------
# Public tool functions
# ---------------------------------------------------------------------------

def read_file(filepath: str) -> dict:
    """Read the full text content of a .txt, .pdf, or .docx file.

    Args:
        filepath: Path relative to the project root (scripts/).

    Returns:
        On success: {"success": True, "content": str, "metadata": dict}
        On failure: {"success": False, "error": str, "code": str, "filepath": str}
    """
    ok, resolved, msg = validate_path(filepath, must_exist=True)
    if not ok:
        code = (
            ErrorCode.PATH_TRAVERSAL
            if "traversal" in msg.lower()
            else ErrorCode.UNSUPPORTED_FORMAT
            if "unsupported" in msg.lower()
            else ErrorCode.FILE_NOT_FOUND
        )
        return _build_error(msg, code, filepath=filepath)

    try:
        content = _extract_text(resolved)
    except PermissionError:
        return _build_error(
            f"Permission denied reading: {filepath}",
            ErrorCode.PERMISSION_DENIED,
            filepath=filepath,
        )
    except Exception as exc:
        return _build_error(
            f"Failed to parse file: {exc}",
            ErrorCode.PARSE_ERROR,
            filepath=filepath,
        )

    if not content.strip():
        return _build_error(
            "File is empty",
            ErrorCode.EMPTY_FILE,
            filepath=filepath,
            metadata=_file_metadata(resolved),
        )

    return _build_success({"content": content, "metadata": _file_metadata(resolved)})


def list_files(directory: str, extension: Optional[str] = None) -> dict:
    """List files in a directory, optionally filtered by extension.

    Args:
        directory: Path relative to the project root (scripts/).
        extension: Optional extension filter, e.g. ".pdf". Case-insensitive.

    Returns:
        On success: {"success": True, "files": list[dict], "count": int}
        On failure: {"success": False, "error": str, "code": str}
    """
    if not directory or not directory.strip():
        return _build_error("Empty directory path provided", ErrorCode.INVALID_ARGS)

    try:
        resolved: Path = (BASE_DIR / directory).resolve()
    except Exception:
        return _build_error("Invalid directory path", ErrorCode.INVALID_ARGS)

    # Path traversal guard
    try:
        resolved.relative_to(BASE_DIR)
    except ValueError:
        return _build_error(
            f"Path traversal detected: {directory}",
            ErrorCode.PATH_TRAVERSAL,
        )

    if not resolved.exists():
        return _build_error(
            f"Directory not found: {directory}",
            ErrorCode.DIR_NOT_FOUND,
            directory=directory,
        )

    if not resolved.is_dir():
        return _build_error(
            f"Path is not a directory: {directory}",
            ErrorCode.DIR_NOT_FOUND,
            directory=directory,
        )

    # Normalise extension filter
    ext_filter: Optional[str] = None
    if extension:
        ext_filter = extension.lower() if extension.startswith(".") else f".{extension.lower()}"

    try:
        entries = []
        for item in sorted(resolved.iterdir()):
            if not item.is_file():
                continue
            if ext_filter and item.suffix.lower() != ext_filter:
                continue
            stat = item.stat()
            entries.append(
                {
                    "filename": item.name,
                    "path": str(item.relative_to(BASE_DIR)),
                    "size": stat.st_size,
                    "extension": item.suffix.lower(),
                }
            )
    except PermissionError:
        return _build_error(
            f"Permission denied reading directory: {directory}",
            ErrorCode.PERMISSION_DENIED,
        )

    return _build_success({"files": entries, "count": len(entries)})


def write_file(filepath: str, content: str) -> dict:
    """Write text content to a file, creating parent directories as needed.

    Args:
        filepath: Destination path relative to the project root (scripts/).
        content: String content to write.

    Returns:
        On success: {"success": True, "filepath": str, "metadata": dict}
        On failure: {"success": False, "error": str, "code": str, "filepath": str}
    """
    if content is None:
        return _build_error("Content must not be None", ErrorCode.INVALID_ARGS, filepath=filepath)

    ok, resolved, msg = validate_path(filepath, must_exist=False, for_write=True)
    if not ok:
        code = (
            ErrorCode.PATH_TRAVERSAL
            if "traversal" in msg.lower()
            else ErrorCode.UNSUPPORTED_FORMAT
            if "unsupported" in msg.lower()
            else ErrorCode.INVALID_ARGS
        )
        return _build_error(msg, code, filepath=filepath)

    # Extra safety: only allow writing .txt files to avoid injecting binaries
    ext = resolved.suffix.lower()
    if ext and ext not in {".txt", ".md"}:
        return _build_error(
            f"write_file only supports .txt and .md outputs, got: '{ext}'",
            ErrorCode.UNSUPPORTED_FORMAT,
            filepath=filepath,
        )

    try:
        resolved.parent.mkdir(parents=True, exist_ok=True)
        resolved.write_text(content, encoding="utf-8")
    except PermissionError:
        return _build_error(
            f"Permission denied writing: {filepath}",
            ErrorCode.PERMISSION_DENIED,
            filepath=filepath,
        )
    except OSError as exc:
        return _build_error(
            f"Write error: {exc}",
            ErrorCode.WRITE_ERROR,
            filepath=filepath,
        )

    return _build_success(
        {
            "filepath": str(resolved.relative_to(BASE_DIR)),
            "metadata": _file_metadata(resolved),
        }
    )


def search_in_file(filepath: str, keyword: str) -> dict:
    """Case-insensitive keyword search within a file.

    Args:
        filepath: Path relative to the project root (scripts/).
        keyword: Search term (case-insensitive).

    Returns:
        On success: {"success": True, "matches": list[dict], "count": int}
        On failure: {"success": False, "error": str, "code": str}
    """
    if not keyword or not keyword.strip():
        return _build_error("Keyword must not be empty", ErrorCode.INVALID_ARGS, filepath=filepath)

    ok, resolved, msg = validate_path(filepath, must_exist=True)
    if not ok:
        code = (
            ErrorCode.PATH_TRAVERSAL
            if "traversal" in msg.lower()
            else ErrorCode.UNSUPPORTED_FORMAT
            if "unsupported" in msg.lower()
            else ErrorCode.FILE_NOT_FOUND
        )
        return _build_error(msg, code, filepath=filepath)

    try:
        content = _extract_text(resolved)
    except PermissionError:
        return _build_error(
            f"Permission denied reading: {filepath}",
            ErrorCode.PERMISSION_DENIED,
            filepath=filepath,
        )
    except Exception as exc:
        return _build_error(
            f"Failed to parse file: {exc}",
            ErrorCode.PARSE_ERROR,
            filepath=filepath,
        )

    needle = keyword.lower()
    matches = []
    for line_no, line in enumerate(content.splitlines(), start=1):
        if needle in line.lower():
            matches.append({"line_number": line_no, "line": line.strip()})

    return _build_success(
        {
            "matches": matches,
            "count": len(matches),
            "keyword": keyword,
            "filepath": str(resolved.relative_to(BASE_DIR)),
        }
    )
