from pathlib import Path
from typing import List
import fitz  # PyMuPDF

def is_scanned_pdf(pdf_path: Path) -> bool:
    with fitz.open(pdf_path) as doc:
        for page in doc:
            text = page.get_text("text") or ""
            if text.strip():
                return False
            if page.get_images(full=True):
                continue
    return True

def pdf_to_images(pdf_path: Path, dpi: int = 300) -> List[Path]:
    out_dir = pdf_path.parent / "_images"
    out_dir.mkdir(parents=True, exist_ok=True)
    images: List[Path] = []
    zoom = dpi / 72.0
    mat = fitz.Matrix(zoom, zoom)
    with fitz.open(pdf_path) as doc:
        for i, page in enumerate(doc):
            pix = page.get_pixmap(matrix=mat, alpha=False)
            img_path = out_dir / f"{pdf_path.stem}_page_{i+1}.png"
            pix.save(img_path)
            images.append(img_path)
    return images

def extract_text_pymupdf(pdf_path: Path) -> str:
    texts: List[str] = []
    with fitz.open(pdf_path) as doc:
        for page in doc:
            texts.append(page.get_text("text"))
    return "\n".join(texts)
