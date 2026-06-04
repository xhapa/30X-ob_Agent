import re
from pathlib import Path

import fire

from utils.pdf_to_md import pdf_to_markdown


def _next_counter(out_dir: Path) -> int:
    out_dir.mkdir(parents=True, exist_ok=True)
    max_num = 0
    for f in out_dir.glob("[0-9][0-9]_30X_*.md"):
        m = re.match(r"(\d+)", f.name)
        if m:
            max_num = max(max_num, int(m.group(1)))
    return max_num + 1


def _extract_name(pdf_path: Path) -> str:
    m = re.match(r"30X_Doc\d+_(.+)", pdf_path.stem)
    return m.group(1) if m else pdf_path.stem


def convert(path: str, output: str | None = None, name: str | None = None):
    """Convert PDF(s) to Markdown."""
    p = Path(path)
    out_dir = Path(output) if output else Path(__file__).resolve().parent / "knowledge"
    counter = _next_counter(out_dir)

    if p.is_dir():
        pdfs = sorted(p.glob("*.pdf"))
        if not pdfs:
            print(f"No PDF files found in: {p}")
            return

        for pdf in pdfs:
            desc = name if name else _extract_name(pdf)
            out = out_dir / f"{counter:02d}_30X_{desc}.md"
            pdf_to_markdown(str(pdf), str(out))
            counter += 1

        print(f"Converted {len(pdfs)} PDFs → {out_dir}")
    else:
        desc = name if name else _extract_name(p)
        out = out_dir / f"{counter:02d}_30X_{desc}.md"
        pdf_to_markdown(str(path), str(out))
        print(f"Markdown saved to: {out}")


if __name__ == "__main__":
    fire.Fire(convert)
