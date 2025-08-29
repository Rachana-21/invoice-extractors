from pathlib import Path
from typing import List
from PIL import Image, ImageOps, ImageFilter
import pytesseract
from .config import OCRConfig
from .ingestion import pdf_to_images

def _preprocess(img: Image.Image) -> Image.Image:
    g = img.convert("L")
    g = ImageOps.autocontrast(g)
    g = g.filter(ImageFilter.MedianFilter(size=3))
    g = g.point(lambda p: 255 if p > 180 else 0, mode="1")
    return g.convert("L")

def ocr_images(image_paths: List[Path], cfg: OCRConfig) -> str:
    if cfg.tesseract_cmd:
        pytesseract.pytesseract.tesseract_cmd = cfg.tesseract_cmd
    custom = f"--psm {cfg.psm} --oem {cfg.oem} -c preserve_interword_spaces=1"
    texts: List[str] = []
    for img_path in image_paths:
        img = Image.open(img_path)
        img = _preprocess(img)
        text = pytesseract.image_to_string(img, lang=cfg.lang, config=custom)
        texts.append(text)
    return "\n".join(texts)

def ocr_pdf(pdf_path: Path, cfg: OCRConfig) -> str:
    images = pdf_to_images(pdf_path, dpi=cfg.dpi)
    return ocr_images(images, cfg)

def extract_text_tesseract(image_path: Path, tesseract_path: str = "tesseract", psm: int = 6, oem: int = 3) -> str:
    pytesseract.pytesseract.tesseract_cmd = tesseract_path
    custom = f"--psm {psm} --oem {oem} -c preserve_interword_spaces=1"
    img = Image.open(image_path)
    img = _preprocess(img)
    return pytesseract.image_to_string(img, config=custom)
