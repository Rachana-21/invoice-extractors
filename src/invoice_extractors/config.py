from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional

@dataclass
class OCRConfig:
    engine: str = "tesseract"
    tesseract_cmd: Optional[str] = None
    lang: str = "eng"
    dpi: int = 350
    psm: int = 6
    oem: int = 3

@dataclass
class ExtractConfig:
    use_invoice2data: bool = False
    template_dirs: Optional[List[Path]] = None

@dataclass
class RuntimeConfig:
    workers: int = 2
    output_formats: List[str] = field(default_factory=lambda: ["json", "csv"])

@dataclass
class AppConfig:
    ocr: OCRConfig = field(default_factory=OCRConfig)
    extract: ExtractConfig = field(default_factory=ExtractConfig)
    runtime: RuntimeConfig = field(default_factory=RuntimeConfig)
