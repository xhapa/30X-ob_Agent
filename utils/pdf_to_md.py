from pathlib import Path

import pymupdf4llm


def pdf_to_markdown(pdf_path: str, output_path: str | None = None) -> str:
    pdf_path = Path(pdf_path)
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")
    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError(f"Not a PDF file: {pdf_path}")

    md_text = pymupdf4llm.to_markdown(str(pdf_path))

    if output_path is None:
        knowledge_dir = Path(__file__).resolve().parent.parent / "knowledge"
        knowledge_dir.mkdir(parents=True, exist_ok=True)
        output_path = knowledge_dir / pdf_path.with_suffix(".md").name
    else:
        output_path = Path(output_path)

    output_path.write_text(md_text, encoding="utf-8")

    return md_text
