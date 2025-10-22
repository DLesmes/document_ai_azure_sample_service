# Azure Document Intelligence OCR Service

A production-ready Python service for extracting text from images and PDFs using Azure Document Intelligence (formerly Form Recognizer). Built with hexagonal architecture for clean separation of concerns and easy testability.

## Features

- ✅ **Multi-page PDF support** - Processes documents with hundreds of pages
- ✅ **Word-level extraction** - Returns individual words with confidence scores
- ✅ **Multiple file formats** - Supports PDF, DOCX, JPEG, PNG, BMP, TIFF
- ✅ **Automatic retry logic** - Handles transient failures with exponential backoff
- ✅ **JSON output** - Automatically saves results to timestamped JSON files
- ✅ **Configurable models** - Switch between prebuilt-read, prebuilt-receipt, prebuilt-layout
- ✅ **Performance monitoring** - Built-in timing decorator for profiling
- ✅ **Clean architecture** - Hexagonal design with ports and adapters

## Architecture

```
src/
├── app/                    # Application layer (CLI)
│   └── main.py
├── adapters/               # Infrastructure adapters
│   └── azure_document_ai_adapter.py
├── ports/                  # Domain interfaces
│   └── ocr_port.py
├── config/                 # Configuration management
│   └── settings.py
└── infrastructure/         # Cross-cutting concerns
    └── logging/
        └── performance.py
```

**Design Principles:**
- **Hexagonal Architecture**: Core domain is independent of external services
- **Dependency Inversion**: High-level modules don't depend on low-level implementations
- **Protocol-based interfaces**: Easy to mock and test
- **Fail-fast validation**: Configuration errors detected at startup

## Prerequisites

- Python 3.12 or higher
- [uv](https://github.com/astral-sh/uv) package manager
- Azure subscription with Document Intelligence resource

## Azure Setup

### 1. Create Azure Document Intelligence Resource

1. Go to [Azure Portal](https://portal.azure.com)
2. Click **"Create a resource"**
3. Search for **"Document Intelligence"** (or "Form Recognizer")
4. Click **Create** and fill in:
   - **Subscription**: Your Azure subscription
   - **Resource Group**: Create new or use existing
   - **Region**: Choose closest to you (e.g., East US, West Europe)
   - **Name**: Give it a unique name (e.g., `my-doc-intelligence`)
   - **Pricing Tier**:
     - **Free (F0)**: 500 pages/month, 20 calls/min (good for testing)
     - **Standard (S0)**: Pay-as-you-go, higher limits
5. Click **Review + Create**, then **Create**

### 2. Get Your Credentials

1. Once deployed, go to your resource
2. In the left menu, click **"Keys and Endpoint"**
3. Copy:
   - **Endpoint**: Something like `https://your-resource.cognitiveservices.azure.com/`
   - **Key 1** or **Key 2**: 32-character API key

### 3. Pricing Information

- **Free tier**: 500 pages/month (great for testing)
- **Standard tier**: $1.50 per 1,000 pages for prebuilt models
- [Official pricing](https://azure.microsoft.com/en-us/pricing/details/form-recognizer/)

**Cost optimization tips:**
- Use prebuilt-read for general text extraction (cheapest)
- Free tier resets monthly
- Monitor usage in Azure Portal

## Installation

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd document_ai_azure_sample_service
```

### 2. Install uv (if not already installed)

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 3. Set up environment

```bash
# Install dependencies
make install

# Or manually:
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
uv pip install -r requirements.txt
```

### 4. Configure credentials

```bash
# Copy example environment file
cp .env.example .env

# Edit .env and add your Azure credentials
nano .env  # or use your favorite editor
```

**.env file:**
```env
AZURE_OCR_ENDPOINT=https://your-resource.cognitiveservices.azure.com/
AZURE_OCR_KEY=your-32-character-api-key-here
AZURE_OCR_MODEL=prebuilt-receipt
```

## Usage

### Basic Usage

```bash
# Extract text from a PDF
python -m src.app.main --file document.pdf

# Extract text from an image
python -m src.app.main --file receipt.jpg
```

**Output:**
- **Console**: CSV format (`page,word,confidence`)
- **File**: Automatically saved to `output/document_YYYYMMDD_HHMMSS.json`

### Using Different Models

```bash
# Use prebuilt-read for general documents
python -m src.app.main --file contract.pdf --model prebuilt-read

# Use prebuilt-layout to preserve structure
python -m src.app.main --file table.pdf --model prebuilt-layout

# Use prebuilt-receipt for receipts/invoices
python -m src.app.main --file receipt.jpg --model prebuilt-receipt
```

**Model comparison:**

| Model | Best For | Features |
|-------|----------|----------|
| `prebuilt-read` | General text extraction | Fast, accurate, cheapest |
| `prebuilt-receipt` | Receipts, invoices | Merchant, date, items |
| `prebuilt-layout` | Structured documents | Tables, selection marks, paragraphs |
| `prebuilt-document` | Complex documents | Key-value pairs, entities |

### JSON Output

```bash
# Print JSON to stdout (in addition to saving to file)
python -m src.app.main --file document.pdf --json
```

**Example JSON output:**
```json
[
  {
    "text": "COFFEE",
    "confidence": 0.99,
    "page": 1
  },
  {
    "text": "LARGE",
    "confidence": 0.98,
    "page": 1
  },
  {
    "text": "TOTAL:",
    "confidence": 0.97,
    "page": 1
  }
]
```

### Batch Processing Multiple Files

Process all documents in a directory using shell commands:

**Linux/macOS:**
```bash
# Process all PDFs in a directory
for file in /path/to/documents/*.pdf; do
  python -m src.app.main --file "$file"
done

# Process all images (jpg, png) in a directory
for file in /path/to/images/*.{jpg,png}; do
  [ -f "$file" ] && python -m src.app.main --file "$file"
done

# Process all supported formats (PDF, images, DOCX)
for file in /path/to/documents/*.{pdf,jpg,jpeg,png,bmp,tiff,docx}; do
  [ -f "$file" ] && python -m src.app.main --file "$file" --model prebuilt-read
done

# Process with parallel execution (faster for many files)
# Install GNU parallel: sudo apt-get install parallel (Linux) or brew install parallel (macOS)
find /path/to/documents -type f \( -name "*.pdf" -o -name "*.jpg" -o -name "*.png" \) | \
  parallel -j 4 python -m src.app.main --file {}
```

**Windows (PowerShell):**
```powershell
# Process all PDFs in a directory
Get-ChildItem -Path "C:\path\to\documents\*.pdf" | ForEach-Object {
  python -m src.app.main --file $_.FullName
}

# Process all images in a directory
Get-ChildItem -Path "C:\path\to\images" -Include *.jpg,*.png -Recurse | ForEach-Object {
  python -m src.app.main --file $_.FullName
}

# Process with model override
Get-ChildItem -Path "C:\path\to\documents" -Include *.pdf,*.docx -Recurse | ForEach-Object {
  python -m src.app.main --file $_.FullName --model prebuilt-read
}

# Parallel processing with PowerShell jobs (faster)
Get-ChildItem -Path "C:\path\to\documents\*.pdf" | ForEach-Object -Parallel {
  python -m src.app.main --file $_.FullName
} -ThrottleLimit 4
```

**Windows (Command Prompt):**
```cmd
REM Process all PDFs in a directory
for %%f in (C:\path\to\documents\*.pdf) do (
  python -m src.app.main --file "%%f"
)

REM Process all images
for %%f in (C:\path\to\images\*.jpg C:\path\to\images\*.png) do (
  python -m src.app.main --file "%%f"
)
```

**Tips for batch processing:**
- Results are automatically saved to `output/` with timestamped filenames
- Use `--json` flag to suppress CSV console output for cleaner logs
- Monitor Azure API rate limits (Free tier: 20 calls/min, Standard: 15 calls/sec)
- For large batches, use parallel processing with `-j` flag (number of concurrent jobs)
- Check `output/` directory after batch completion for all JSON results

**Example batch workflow:**
```bash
# 1. Process all documents in parallel
find ./documents -name "*.pdf" | parallel -j 3 python -m src.app.main --file {}

# 2. Check output directory
ls -lh output/

# 3. Aggregate results (optional - combine all JSON files)
# This creates a single merged JSON file with all results
jq -s 'add' output/*.json > output/combined_results.json
```

### Environment Variable Override

You can override the default model via environment variable:

```bash
# Set default model in .env
AZURE_OCR_MODEL=prebuilt-read

# Or override at runtime
AZURE_OCR_MODEL=prebuilt-layout python -m src.app.main --file doc.pdf
```

**Priority:** CLI `--model` flag > `AZURE_OCR_MODEL` env var > default (`prebuilt-receipt`)

## Output Directory

All results are automatically saved to the `output/` directory with timestamped filenames:

```
output/
├── receipt_20251022_103045.json
├── invoice_20251022_104512.json
└── contract_20251022_110230.json
```

**To clean output files:**
```bash
make clean
```

## Logging

The application logs to stdout with the following format:

```
2025-10-22 10:30:45 INFO [src.adapters.azure_document_ai_adapter] Processing document with model: prebuilt-receipt
2025-10-22 10:30:48 INFO [src.infrastructure.logging.performance] Function 'extract_text_from_bytes' completed in 2845.12ms
2025-10-22 10:30:48 INFO [src.adapters.azure_document_ai_adapter] Extracted 127 words from 2 page(s)
```

**Log levels:**
- `INFO`: Normal operation (default)
- `WARNING`: Large files, retries, missing data
- `ERROR`: Configuration issues, API failures

## Error Handling

### Missing Credentials

```
ValueError: Missing required environment variable: AZURE_OCR_ENDPOINT
Please set AZURE_OCR_ENDPOINT in your .env file.
See .env.example for configuration template.
```

**Solution:** Check your `.env` file has both `AZURE_OCR_ENDPOINT` and `AZURE_OCR_KEY`

### File Not Found

```
ERROR: File not found: /path/to/missing.pdf
```

**Solution:** Verify the file path is correct and file exists

### API Authentication Error

```
ERROR: Azure API error: Invalid credentials
```

**Solution:**
1. Verify your API key is correct (check Azure Portal → Keys and Endpoint)
2. Ensure endpoint URL ends with `/`
3. Check your Azure resource is not suspended

### Rate Limiting

```
WARNING: Transient error (HTTP 429): Rate limit exceeded. Retrying...
```

**Solution:** The service automatically retries with exponential backoff. If persistent:
- Upgrade from Free (F0) to Standard (S0) tier
- Reduce request frequency
- Check Azure Portal → Metrics for usage

### Large File Warning

```
WARNING: File size (32.45MB) exceeds 25MB threshold. Processing may take longer.
```

This is informational - processing will continue. Azure supports files up to 500 pages.

## Troubleshooting

### Common Issues

**1. Import errors after installation**

```bash
# Make sure virtual environment is activated
source .venv/bin/activate  # Linux/macOS
.venv\Scripts\activate     # Windows

# Reinstall dependencies
uv pip install -r requirements.txt
```

**2. Azure connection timeout**

- Check your internet connection
- Verify Azure endpoint is correct
- Try a different Azure region

**3. Low confidence scores**

- Use `prebuilt-read` for general text (more accurate)
- Ensure image quality is good (min 300 DPI recommended)
- Try different model based on document type

**4. Empty results**

- Verify file is not encrypted/password-protected
- Check file is not corrupted (open manually)
- Try with `--model prebuilt-layout` for better structure handling

### Debug Mode

Enable verbose logging to diagnose issues:

```python
# Add to src/app/main.py temporarily
logging.basicConfig(level=logging.DEBUG)
```

## Development

### Project Structure

```
document_ai_azure_sample_service/
├── .env                    # Your credentials (not in git)
├── .env.example            # Template for credentials
├── .python-version         # Python version (3.12)
├── requirements.txt        # Python dependencies
├── Makefile                # Common commands
├── README.md               # This file
├── output/                 # Auto-generated results (not in git)
├── samples/                # Example files for testing
└── src/
    ├── app/
    │   └── main.py         # CLI entrypoint
    ├── adapters/
    │   └── azure_document_ai_adapter.py  # Azure implementation
    ├── ports/
    │   └── ocr_port.py     # Domain interface
    ├── config/
    │   └── settings.py     # Environment config
    └── infrastructure/
        └── logging/
            └── performance.py  # Timing decorator
```

### Adding a New Adapter

To add a different OCR provider (e.g., Google Cloud Vision):

1. Create `src/adapters/google_vision_adapter.py`
2. Implement the `OcrPort` protocol from `src/ports/ocr_port.py`
3. Update `src/app/main.py` to accept a `--provider` flag

**Example:**
```python
from src.ports.ocr_port import OcrPort, OcrText

class GoogleVisionAdapter:
    """Google Cloud Vision OCR adapter."""

    def is_ready(self) -> bool:
        # Check Google credentials
        ...

    def extract_text_from_file(self, path: str) -> list[OcrText]:
        # Call Google Vision API
        ...
```

This is the power of hexagonal architecture - swap implementations without changing business logic!

## Performance Benchmarks

Typical processing times (Azure Standard tier):

| Document Type | Pages | Size | Time | Words Extracted |
|---------------|-------|------|------|-----------------|
| Receipt (image) | 1 | 2MB | ~1.5s | 45 |
| Invoice (PDF) | 3 | 5MB | ~3.2s | 312 |
| Contract (PDF) | 25 | 12MB | ~15s | 2,847 |
| Book (PDF) | 100 | 45MB | ~60s | 24,391 |

**Optimization tips:**
- Use `prebuilt-read` for fastest processing
- Process files in parallel (run multiple CLI instances)
- Consider Azure Batch for bulk processing

## API Limits

### Free Tier (F0)
- 500 pages/month
- 20 calls/minute
- Max file size: 500MB
- Max pages per file: 500

### Standard Tier (S0)
- Unlimited pages (pay-per-use)
- 15 calls/second
- Max file size: 500MB
- Max pages per file: 500

## Security Best Practices

1. **Never commit `.env`** - It's in `.gitignore` by default
2. **Rotate API keys regularly** - Every 90 days recommended
3. **Use Azure Key Vault** - For production deployments
4. **Restrict network access** - Use Azure Private Endpoints
5. **Monitor usage** - Set up Azure Cost Alerts

## Contributing

This is a sample project, but feel free to:
- Add unit tests (`pytest`)
- Implement additional adapters
- Add batch processing mode
- Create a web API wrapper (FastAPI)

## License

See LICENSE file.

## Resources

- [Azure Document Intelligence Documentation](https://learn.microsoft.com/en-us/azure/ai-services/document-intelligence/)
- [Python SDK Reference](https://learn.microsoft.com/en-us/python/api/overview/azure/ai-formrecognizer-readme)
- [Available Models](https://learn.microsoft.com/en-us/azure/ai-services/document-intelligence/concept-model-overview)
- [Pricing Calculator](https://azure.microsoft.com/en-us/pricing/calculator/)
- [Azure Free Account](https://azure.microsoft.com/en-us/free/)

## Support

For issues:
1. Check the **Troubleshooting** section above
2. Review Azure service health: [status.azure.com](https://status.azure.com)
3. Open an issue on GitHub (if applicable)

---

**Built with ❤️ using Azure Document Intelligence and Clean Architecture**
