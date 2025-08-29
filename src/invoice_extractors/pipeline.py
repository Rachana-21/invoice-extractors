from pathlib import Path
from typing import Dict, List
from concurrent.futures import ProcessPoolExecutor
import traceback

from .ocr import ocr_pdf
from .ingestion import is_scanned_pdf, extract_text_pymupdf
from .extract_kv import extract_key_values
from .output_writers import write_outputs
from .config import AppConfig


def process_single_pdf(
    pdf_path: Path,
    output_dir: Path,
    cfg: AppConfig,
    mode: str = "auto",
    use_invoice2data: bool = False,
    fields_only: bool = False,
) -> Dict[str, str]:
    """
    Process a single PDF and return extracted fields.
    """
    try:
        # Decide OCR vs text extraction
        if mode == "ocr" or (mode == "auto" and is_scanned_pdf(pdf_path)):
            text = ocr_pdf(pdf_path, cfg.ocr)
        else:
            text = extract_text_pymupdf(pdf_path)

        # Extract structured fields
        kv = extract_key_values(text)

        if not fields_only:
            kv["raw_text"] = text

        # Save outputs
        write_outputs(pdf_path, output_dir, kv, cfg.runtime.output_formats)
        return kv

    except Exception as e:
        print(f"[ERROR] Failed processing {pdf_path.name}: {e}")
        traceback.print_exc()
        return {"error": str(e), "file": str(pdf_path)}


def process_batch(
    input_dir: str,
    output_dir: str,
    workers: int = 1,
    formats: List[str] = ["json"],
    mode: str = "auto",
    use_invoice2data: bool = False,
    fields_only: bool = False,
):
    """
    Process all PDFs in a directory.
    """
    in_dir = Path(input_dir)
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    pdfs = list(in_dir.glob("*.pdf"))
    if not pdfs:
        print(f"[WARN] No PDFs found in {in_dir}")
        return

    cfg = AppConfig()
    cfg.runtime.output_formats = formats
    cfg.runtime.workers = workers
    cfg.extract.use_invoice2data = use_invoice2data

    if workers > 1:
        with ProcessPoolExecutor(max_workers=workers) as ex:
            futures = [
                ex.submit(
                    process_single_pdf,
                    pdf,
                    out_dir,
                    cfg,
                    mode,
                    use_invoice2data,
                    fields_only,
                )
                for pdf in pdfs
            ]
            results = [f.result() for f in futures]
    else:
        results = [
            process_single_pdf(
                pdf,
                out_dir,
                cfg,
                mode,
                use_invoice2data,
                fields_only,
            )
            for pdf in pdfs
        ]

    print(f"[INFO] Processed {len(results)} PDFs. Outputs in {out_dir}")
    return results
