## Invoice Extractors (Python 3.11)

### Overview
This project provides a modular pipeline to extract structured fields (invoice number, date, total) and raw text from digital and scanned PDF invoices. It supports batch processing with parallelism and outputs the results in JSON and CSV formats.

### Pipeline Diagram
```mermaid
graph TD
  A[PDFs] --> B{Ingestion}
  B -->|Digital| C[Text via PyMuPDF]
  B -->|Scanned| D[OCR via Tesseract + Preprocessing]
  C --> E[Key-Value Extraction: Regex + Normalization]
  D --> E
  E --> F[Writers JSON/CSV]
  F --> G[Outputs]
```

### Implementation Details
- **PyMuPDF (fitz)**: Fast and accurate text extraction for digital PDFs.
- **Tesseract OCR + Preprocessing**: Robust OCR for scanned PDFs. Images are preprocessed (grayscale, contrast adjustment, median filtering, binarization) to improve accuracy.
- **Regex + Normalization**: Custom patterns and validation functions to robustly extract invoice number, date, and total amount.
- **Click**: Provides a clean and ergonomic CLI interface.
- **joblib / concurrent futures**: Enables parallel batch processing.
- **pandas**: Used for structured data export (JSON/CSV).

### Project Structure
```
src/
  cli.py
  invoice_extractors/
    __init__.py
    config.py
    ingestion.py
    ocr.py
    extract_kv.py
    normalize.py
    output_writers.py
    pipeline.py
requirements.txt
output/
data/
```

### Build & Setup (Windows, Python 3.11.9)
1. Open Windows PowerShell in project root `invoice-extractors`.
2. Create a virtual environment:
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
$env:PIP_DISABLE_PIP_VERSION_CHECK=1
python -V
```
3. Install Tesseract (via Chocolatey or from installer) and ensure it is in PATH.
4. Install Python dependencies:
```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

If `pdf2image` needs poppler on Windows, use this robust PowerShell script to fetch and set up the latest Poppler release:
```powershell
$ErrorActionPreference = 'Stop'
$popDir = "$env:USERPROFILE\poppler"
New-Item -ItemType Directory -Force -Path $popDir | Out-Null
# Get latest release asset URL from GitHub
$release = Invoke-RestMethod -Uri "https://api.github.com/repos/oschwartz10612/poppler-windows/releases/latest" -Headers @{ "User-Agent" = "pwsh" }
$asset = $release.assets | Where-Object { $_.name -match 'Release-.*\.zip' } | Select-Object -First 1
if (-not $asset) { throw "Could not find Poppler release asset." }
$zipPath = "$env:TEMP\poppler.zip"
Invoke-WebRequest -UseBasicParsing -Uri $asset.browser_download_url -OutFile $zipPath
Expand-Archive -Force -Path $zipPath -DestinationPath $popDir
$sub = Get-ChildItem -Directory $popDir | Sort-Object LastWriteTime -Descending | Select-Object -First 1 -ExpandProperty FullName
$bin = Join-Path $sub "Library\bin"; if (-Not (Test-Path $bin)) { $bin = Join-Path $sub "bin" }
$env:PATH = "$bin;$env:PATH"
where pdfinfo
where pdftotext
```


### Running the Extractor
**Always activate your venv and set PYTHONPATH before running extraction commands:**
```powershell
.\.venv\Scripts\Activate.ps1
$env:PYTHONPATH="src"
```

- **Batch directory + parallel extraction:**
```powershell
python -m src.cli extract --input .\data --output .\output --workers 4 --formats json,csv --mode auto --fields-only
```

- **OCR only mode:**
```powershell
python -m src.cli extract --input .\data --output .\output --formats json,csv --mode ocr
```

- **Text only mode:**
```powershell
python -m src.cli extract --input .\data --output .\output --formats json,csv --mode text
```

Outputs are written to `output/`: `<filename>.json` and `<filename>.csv`.

### Testing
Run the extractor on the provided `data/` directory:
```powershell
python -m src.cli extract --input .\data --output .\output --workers 2
```
Inspect JSON/CSV in `output/`.

### Security
- No hardcoded credentials, use env vars if needed.
- `.gitignore` excludes venv, outputs, and local files.


### Accuracy & Speed Comparison Report

| Tool/Mode         | Accuracy (Fields) | Speed (per file) | Notes |
|-------------------|-------------------|------------------|-------|
| PyMuPDF (digital) | High              | Fast             | Best for digital PDFs |
| Tesseract (OCR)   | Medium-High (depends on DPI/PSM, preprocessing improves results) | Medium | Use DPI 350+, PSM 6 for best results |

**Findings:**
- PyMuPDF is fastest and most accurate for digital PDFs.
- Tesseract OCR accuracy depends heavily on scan quality. Preprocessing (grayscale, contrast, binarization) improves recognition.
- Extracted totals and dates are normalized for consistency.

**Timing Example:**
```powershell
Measure-Command { python -m src.cli extract --input .\data --workers 4 }
```

### License
Apache-2.0 (see LICENSE).
