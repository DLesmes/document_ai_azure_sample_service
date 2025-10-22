"""CLI application for Azure Document Intelligence OCR."""

import argparse
import json
import logging
import os
import sys
from datetime import datetime
from pathlib import Path

from src.adapters.azure_document_ai_adapter import AzureDocumentAIAdapter
from src.config.settings import settings
from src.ports.ocr_port import OcrText

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

logger = logging.getLogger(__name__)


def setup_output_directory() -> Path:
    """
    Ensure the output directory exists.

    Returns:
        Path to the output directory
    """
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)
    return output_dir


def save_results_to_json(results: list[OcrText], input_file: str) -> str:
    """
    Save OCR results to a timestamped JSON file in the output directory.

    Args:
        results: List of extracted text items
        input_file: Original input file path

    Returns:
        Path to the saved JSON file
    """
    output_dir = setup_output_directory()

    # Create filename from input file and timestamp
    input_name = Path(input_file).stem
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_filename = f"{input_name}_{timestamp}.json"
    output_path = output_dir / output_filename

    # Save results
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    logger.info(f"Results saved to: {output_path}")
    return str(output_path)


def print_csv_output(results: list[OcrText]) -> None:
    """
    Print results in CSV format: page,text,confidence

    Args:
        results: List of extracted text items
    """
    for item in results:
        print(f"{item['page']},{item['text']},{item['confidence']:.4f}")


def main() -> int:
    """
    Main CLI entrypoint.

    Returns:
        Exit code (0 for success, non-zero for error)
    """
    parser = argparse.ArgumentParser(
        description="Extract text from images and PDFs using Azure Document Intelligence",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Extract text from a PDF
  python -m src.app.main --file document.pdf

  # Use a different model
  python -m src.app.main --file receipt.jpg --model prebuilt-read

  # Output in JSON format to stdout (in addition to auto-saved file)
  python -m src.app.main --file invoice.pdf --json

Environment Variables:
  AZURE_OCR_ENDPOINT    Azure Document Intelligence endpoint (required)
  AZURE_OCR_KEY         Azure API key (required)
  AZURE_OCR_MODEL       Default model to use (optional, default: prebuilt-receipt)

Available Models:
  prebuilt-read         General text extraction (recommended for most documents)
  prebuilt-receipt      Optimized for receipts and invoices
  prebuilt-layout       Preserves document structure, tables, selection marks
  prebuilt-document     General document understanding
        """,
    )

    parser.add_argument(
        "--file",
        type=str,
        required=True,
        help="Path to the input file (PDF, image, or document)",
    )

    parser.add_argument(
        "--model",
        type=str,
        default=None,
        help=f"Azure model to use (default: {settings.default_model})",
    )

    parser.add_argument(
        "--json",
        action="store_true",
        help="Also output results as JSON to stdout",
    )

    args = parser.parse_args()

    # Validate file exists
    if not os.path.exists(args.file):
        logger.error(f"File not found: {args.file}")
        print(f"ERROR: File not found: {args.file}", file=sys.stderr)
        return 1

    # Determine which model to use (CLI arg overrides env var)
    model_id = args.model if args.model else settings.default_model

    try:
        # Initialize adapter
        logger.info("Initializing Azure Document Intelligence adapter...")
        adapter = AzureDocumentAIAdapter(
            endpoint=settings.endpoint,
            api_key=settings.api_key,
            model_id=model_id,
        )

        # Check readiness
        if not adapter.is_ready():
            logger.error("Azure adapter is not ready. Check your credentials.")
            print("ERROR: Azure adapter is not ready", file=sys.stderr)
            return 1

        # Extract text
        logger.info(f"Processing file: {args.file}")
        results = adapter.extract_text_from_file(args.file)

        if not results:
            logger.warning("No text extracted from document")
            print("WARNING: No text found in document", file=sys.stderr)
            return 0

        # Always save to JSON file (timestamped in output directory)
        json_path = save_results_to_json(results, args.file)

        # Print results to stdout
        if args.json:
            # Print JSON to stdout
            print(json.dumps(results, indent=2, ensure_ascii=False))
        else:
            # Print CSV format to stdout
            print_csv_output(results)

        logger.info(f"Successfully processed {len(results)} words")
        logger.info(f"Results automatically saved to: {json_path}")
        return 0

    except FileNotFoundError as e:
        logger.error(f"File error: {e}")
        print(f"ERROR: {e}", file=sys.stderr)
        return 1

    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        print(f"ERROR: {e}", file=sys.stderr)
        return 1

    except RuntimeError as e:
        logger.error(f"Processing error: {e}")
        print(f"ERROR: {e}", file=sys.stderr)
        return 1

    except Exception as e:
        logger.exception(f"Unexpected error: {e}")
        print(f"ERROR: Unexpected error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
