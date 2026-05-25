from __future__ import annotations

import argparse
import hashlib
import json
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

try:
    from pypdf import PdfReader
except Exception:  # pragma: no cover
    PdfReader = None


SAFE_NAME = re.compile(r"[^A-Za-z0-9._-]")


@dataclass
class OcrPolicy:
    min_chars_per_page: int = 80
    fallback_page_ratio: float = 0.4
    enabled: bool = True


def normalize_filename(raw_name: str) -> str:
    normalized = raw_name.strip().replace(" ", "_").lower()
    return SAFE_NAME.sub("", normalized)


def compute_sha256(file_path: Path) -> str:
    sha = hashlib.sha256()
    with file_path.open("rb") as fp:
        for block in iter(lambda: fp.read(1024 * 1024), b""):
            sha.update(block)
    return sha.hexdigest()


def extract_native_text(pdf_path: Path) -> list[str]:
    if PdfReader is None:
        return []

    reader = PdfReader(str(pdf_path))
    pages: list[str] = []
    for page in reader.pages:
        text = page.extract_text() or ""
        pages.append(text.strip())
    return pages


def evaluate_ocr_policy(pages: list[str], policy: OcrPolicy) -> tuple[bool, list[int], float]:
    if not pages:
        return policy.enabled, [], 1.0

    low_pages = [index + 1 for index, text in enumerate(pages) if len(text) < policy.min_chars_per_page]
    ratio = len(low_pages) / len(pages)
    trigger = policy.enabled and (ratio >= policy.fallback_page_ratio or len(low_pages) > 0)
    return trigger, low_pages, ratio


def chunk_pages(pages: list[str], pdf_id: str, chunk_size: int = 1400, overlap: int = 200) -> list[dict]:
    chunks: list[dict] = []
    for page_number, page_text in enumerate(pages, start=1):
        cursor = 0
        chunk_index = 0
        while cursor < len(page_text):
            end = min(len(page_text), cursor + chunk_size)
            chunk_text = page_text[cursor:end].strip()
            if chunk_text:
                chunk_id = f"{pdf_id}-p{page_number}-c{chunk_index:03d}"
                chunks.append(
                    {
                        "chunk_id": chunk_id,
                        "pdf_id": pdf_id,
                        "page": page_number,
                        "section": None,
                        "text": chunk_text,
                    }
                )
            chunk_index += 1
            if end == len(page_text):
                break
            cursor = max(0, end - overlap)
    return chunks


def write_artifacts(kb_root: Path, pdf_id: str, pages: list[str], metadata: dict, chunks: list[dict]) -> None:
    text_dir = kb_root / "extracted" / "text"
    metadata_dir = kb_root / "extracted" / "metadata"
    chunks_dir = kb_root / "extracted" / "chunks"
    text_dir.mkdir(parents=True, exist_ok=True)
    metadata_dir.mkdir(parents=True, exist_ok=True)
    chunks_dir.mkdir(parents=True, exist_ok=True)

    (text_dir / f"{pdf_id}.txt").write_text("\n\n".join(pages), encoding="utf-8")
    (metadata_dir / f"{pdf_id}.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    (chunks_dir / f"{pdf_id}.chunks.json").write_text(json.dumps(chunks, indent=2), encoding="utf-8")


def ingest(pdf_path: Path, kb_root: Path, policy: OcrPolicy) -> dict:
    source = pdf_path.resolve()
    inbox = kb_root / "pdfs" / "inbox"
    processed = kb_root / "pdfs" / "processed"
    processed.mkdir(parents=True, exist_ok=True)

    normalized_name = normalize_filename(source.name)
    target = processed / normalized_name
    target.write_bytes(source.read_bytes())

    file_hash = compute_sha256(target)
    pdf_id = f"pdf-{file_hash[:12]}"

    pages = extract_native_text(target)
    ocr_triggered, low_text_pages, low_text_ratio = evaluate_ocr_policy(pages, policy)

    metadata = {
        "pdf_id": pdf_id,
        "file_name": target.name,
        "file_hash_sha256": file_hash,
        "mime_type": "application/pdf",
        "ingest_status": "completed",
        "extracted_at": datetime.now(timezone.utc).isoformat(),
        "ocr_audit": {
            "enabled": policy.enabled,
            "min_chars_per_page": policy.min_chars_per_page,
            "fallback_ratio_threshold": policy.fallback_page_ratio,
            "low_text_pages": low_text_pages,
            "low_text_ratio": low_text_ratio,
            "ocr_triggered": ocr_triggered,
        },
    }

    chunks = chunk_pages(pages=pages, pdf_id=pdf_id)
    write_artifacts(kb_root=kb_root, pdf_id=pdf_id, pages=pages, metadata=metadata, chunks=chunks)
    return metadata


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest a PDF into the local KB artifact structure")
    parser.add_argument("pdf", type=Path, help="Path to input PDF")
    parser.add_argument("--kb-root", type=Path, default=Path("."), help="KB root path")
    parser.add_argument("--ocr-min-chars", type=int, default=80)
    parser.add_argument("--ocr-ratio", type=float, default=0.4)
    args = parser.parse_args()

    result = ingest(
        pdf_path=args.pdf,
        kb_root=args.kb_root.resolve(),
        policy=OcrPolicy(min_chars_per_page=args.ocr_min_chars, fallback_page_ratio=args.ocr_ratio),
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
