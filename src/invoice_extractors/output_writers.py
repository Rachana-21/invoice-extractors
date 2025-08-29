from pathlib import Path
from typing import Dict, List
import pandas as pd

def ensure_output_dir(output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)

def write_kv_json(data: Dict, out_path: Path) -> None:
    ensure_output_dir(out_path.parent)
    clean_data = {k: v for k, v in data.items() if k != "raw_text"}
    pd.Series(clean_data).to_json(out_path, force_ascii=False, indent=2)

def write_kv_csv(data: Dict, out_path: Path) -> None:
    ensure_output_dir(out_path.parent)
    clean_data = {k: v for k, v in data.items() if k != "raw_text"}
    pd.DataFrame([clean_data]).to_csv(out_path, index=False)

def write_outputs(pdf_path: Path, output_dir: Path, data: Dict, formats: List[str]) -> None:
    pdf_name = pdf_path.stem
    if "json" in formats:
        write_kv_json(data, output_dir / f"{pdf_name}.json")
    if "csv" in formats:
        write_kv_csv(data, output_dir / f"{pdf_name}.csv")

