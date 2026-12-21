"""Extract text from downloaded source PDFs into sources/*.txt for citation and overlap checks."""
from pathlib import Path
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "sources"

for pdf in sorted(SRC.glob("*.pdf")):
    out = pdf.with_suffix(".txt")
    reader = PdfReader(str(pdf))
    chunks = []
    for i, page in enumerate(reader.pages, start=1):
        try:
            text = page.extract_text() or ""
        except Exception as exc:  # keep going, note the page
            text = f"[extract error: {exc}]"
        chunks.append(f"\n\n===== PAGE {i} =====\n{text}")
    out.write_text("".join(chunks), encoding="utf-8")
    print(f"{pdf.name}: {len(reader.pages)} pages -> {out.name} ({out.stat().st_size:,} bytes)")
