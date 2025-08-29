import click
import os
import shutil
from invoice_extractors import process_batch

def clean_output_dir(output_dir: str):
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    os.makedirs(output_dir, exist_ok=True)

@click.group()
def cli():
    """Invoice Extractor CLI"""
    pass

@cli.command()
@click.option("--input", "input_dir", required=True, help="Input folder with PDFs")
@click.option("--output", "output", required=True, help="Output folder")
@click.option("--workers", default=1, help="Number of workers")
@click.option("--formats", default="json,csv", help="Output formats (comma-separated)")
@click.option("--mode", default="auto", help="Extraction mode: auto|ocr|text")
@click.option("--no-invoice2data", is_flag=True, help="Disable invoice2data")
@click.option("--fields-only", is_flag=True, help="Only extract structured fields")
def extract(input_dir, output, workers, formats, mode, no_invoice2data, fields_only):
    clean_output_dir(output)
    process_batch(
        input_dir=input_dir,
        output_dir=output,
        workers=workers,
        formats=formats.split(","),
        mode=mode,
        use_invoice2data=not no_invoice2data,
        fields_only=fields_only,
    )

if __name__ == "__main__":
    cli()
