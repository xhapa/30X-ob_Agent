import platform
from pathlib import Path
from typing import Any

from pydantic_ai.messages import FunctionToolResultEvent


def ripgrep_install_hint() -> str:
    """Return the most relevant ripgrep install command for this OS."""
    system = platform.system()
    if system == "Darwin":
        return "Install with `brew install ripgrep`."
    if system == "Windows":
        return "Install with `winget install BurntSushi.ripgrep.MSVC`, `choco install ripgrep`, or `scoop install ripgrep`."
    return (
        "Install with your package manager, for example `sudo apt-get install ripgrep`."
    )

def safe_path(path: str, dir: Path) -> Path | None:
    """Resolve a user-supplied path against dir."""
    target = (dir / path).resolve()
    if not target.is_relative_to(dir):
        return None
    return target