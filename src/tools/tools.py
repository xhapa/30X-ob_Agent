import re
from pathlib import Path
import logging
import platform
import shutil
import subprocess
import time

from src.helpers.helpers import ripgrep_install_hint, safe_path

KNOWLEDGE_DIR = (Path(__file__).resolve().parent.parent.parent / "knowledge").resolve()
GREP_TIMEOUT_SECONDS = 30
READ_MAX_LINES = 200
AGENT_REQUEST_LIMIT = 20

def list_files(pattern: str = "*.md") -> str:
    """List files in the notes directory using a glob pattern."""
    # logger.info("list_files(pattern=%r)", pattern)

    if not KNOWLEDGE_DIR.exists():
        return f"Error: notes directory not found at {KNOWLEDGE_DIR}"

    try:
        paths = KNOWLEDGE_DIR.glob(pattern)
    except (NotImplementedError, ValueError) as e:
        return f"Error: invalid glob pattern {pattern!r}: {e}"

    matches = sorted(
        str(path.relative_to(KNOWLEDGE_DIR))
        for path in (p.resolve() for p in paths)
        if path.is_file() and path.is_relative_to(KNOWLEDGE_DIR)
    )
    if not matches:
        return f"No files matched pattern: {pattern}"
    return "\n".join(matches)

def grep(pattern: str, max_results: int = 30, context: int = 0) -> str:
    """Search markdown notes with ripgrep and return matching `file:line:text` lines.

    Set `context` to include N surrounding lines around each match (rg -C). Recently
    edited files come first via `--sortr=modified`. `--no-config` ignores any user
    `~/.ripgreprc` so behavior is identical across machines.
    """
    # logger.info(
    #     "grep(pattern=%r, max_results=%d, context=%d)", pattern, max_results, context
    # )

    if max_results < 1:
        return "Error: max_results must be 1 or greater."
    if context < 0:
        return "Error: context must be 0 or greater."
    if not shutil.which("rg"):
        return f"Error: ripgrep ('rg') is not installed. {ripgrep_install_hint()}"

    cmd = [
        "rg",
        "--line-number",
        "--no-heading",
        "--ignore-case",
        "--no-config",
        "--sortr=modified",
        "--max-count",
        str(max_results),
        "--glob",
        "*.md",
        *(["--context", str(context)] if context > 0 else []),
        "--",
        pattern,
        ".",
    ]

    try:
        result = subprocess.run(
            cmd,
            cwd=KNOWLEDGE_DIR,
            capture_output=True,
            text=True,
            check=False,
            timeout=GREP_TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired:
        # logger.warning("grep timed out for pattern=%r", pattern)
        return f"Error: grep timed out after {GREP_TIMEOUT_SECONDS}s. Try a more specific pattern."

    if result.returncode == 2:
        return f"Error: invalid pattern {pattern!r}: {result.stderr.strip()}"

    if not result.stdout.strip():
        return f"No matches found for pattern: {pattern}"

    lines = result.stdout.splitlines()
    if len(lines) > max_results:
        lines = lines[:max_results] + [
            f"... truncated to {max_results} matches. Try a more specific pattern."
        ]
    return "\n".join(lines)

def read_file(path: str, offset: int = 1, limit: int = READ_MAX_LINES) -> str:
    """Read a bounded line range from a file relative to the knowledge root."""
    # logger.info("read_file(path=%r, offset=%d, limit=%d)", path, offset, limit)

    safe = safe_path(path, KNOWLEDGE_DIR)
    if safe is None:
        return f"Error: path {path!r} is outside the notes directory."
    if not safe.exists():
        return f"Error: file not found: {path}"
    if not safe.is_file():
        return f"Error: {path} is not a file."
    if offset < 1:
        return "Error: offset must be 1 or greater."
    if limit < 1:
        return "Error: limit must be 1 or greater."
    if limit > READ_MAX_LINES:
        return f"Error: limit must be {READ_MAX_LINES} lines or fewer."

    try:
        lines = safe.read_text(encoding="utf-8").splitlines()
    except UnicodeDecodeError:
        return f"Error: {path} is not UTF-8 text."

    end = min(offset + limit - 1, len(lines))
    excerpt = lines[offset - 1 : end]
    if not excerpt:
        return f"No lines found. {path} has {len(lines)} lines."
    return "\n".join(f"{i}: {line}" for i, line in enumerate(excerpt, start=offset))
