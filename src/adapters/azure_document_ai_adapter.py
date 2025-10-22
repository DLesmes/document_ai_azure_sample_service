"""Azure Document Intelligence adapter implementation."""

import io
import logging
import os
from typing import Any

from azure.ai.formrecognizer import DocumentAnalysisClient
from azure.core.credentials import AzureKeyCredential
from azure.core.exceptions import (
    HttpResponseError,
    ServiceRequestError,
)
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from src.infrastructure.logging.performance import timing_decorator
from src.ports.ocr_port import OcrText

logger = logging.getLogger(__name__)


class AzureDocumentAIAdapter:
    """
    Azure Document Intelligence adapter for OCR operations.

    Implements the OcrPort interface using Azure's Document Analysis API.
    Supports multi-page documents and provides retry logic for transient failures.
    """

    def __init__(
        self,
        endpoint: str,
        api_key: str,
        model_id: str = "prebuilt-receipt",
    ) -> None:
        """
        Initialize the Azure Document Intelligence adapter.

        Args:
            endpoint: Azure Document Intelligence endpoint URL
            api_key: Azure API key
            model_id: Model to use (default: prebuilt-receipt)

        Raises:
            ValueError: If credentials are invalid
        """
        self.endpoint = endpoint.strip()
        self.api_key = api_key.strip()
        self.model_id = model_id.strip()

        if not self.endpoint or not self.api_key:
            raise ValueError("Azure endpoint and API key must not be empty")

        # Initialize the client
        try:
            credential = AzureKeyCredential(self.api_key)
            self.client = DocumentAnalysisClient(
                endpoint=self.endpoint,
                credential=credential,
            )
            logger.info(f"Initialized Azure Document Intelligence client with model: {self.model_id}")
        except Exception as e:
            logger.error(f"Failed to initialize Azure client: {e}")
            raise ValueError(f"Failed to initialize Azure client: {e}") from e

    def is_ready(self) -> bool:
        """
        Check if the Azure service is ready.

        Returns:
            True if client is initialized and credentials appear valid
        """
        try:
            # Check that client is initialized and credentials are non-empty
            if not self.client or not self.endpoint or not self.api_key:
                return False

            logger.info("Azure Document Intelligence adapter is ready")
            return True
        except Exception as e:
            logger.warning(f"Readiness check failed: {e}")
            return False

    def extract_text_from_file(self, path: str) -> list[OcrText]:
        """
        Extract text from a file.

        Args:
            path: Path to the file

        Returns:
            List of extracted words with confidence and page info

        Raises:
            FileNotFoundError: If file doesn't exist
            RuntimeError: If OCR processing fails
        """
        if not os.path.exists(path):
            raise FileNotFoundError(f"File not found: {path}")

        # Check file size and warn if large
        file_size_mb = os.path.getsize(path) / (1024 * 1024)
        if file_size_mb > 25:
            logger.warning(
                f"File size ({file_size_mb:.2f}MB) exceeds 25MB threshold. "
                "Processing may take longer."
            )

        logger.info(f"Reading file: {path}")
        with open(path, "rb") as f:
            file_bytes = f.read()

        # Extract file extension for format hint
        _, ext = os.path.splitext(path)
        return self.extract_text_from_bytes(file_bytes, file_ext=ext)

    @timing_decorator
    def extract_text_from_bytes(
        self, data: bytes, *, file_ext: str = ".bin"
    ) -> list[OcrText]:
        """
        Extract text from raw bytes with retry logic.

        Args:
            data: File content as bytes
            file_ext: File extension hint

        Returns:
            List of extracted words with confidence and page info

        Raises:
            RuntimeError: If OCR processing fails after retries
        """
        logger.info(f"Processing document with model: {self.model_id}")

        try:
            results = self._analyze_document_with_retry(data)
            return results
        except Exception as e:
            logger.error(f"Failed to extract text: {e}")
            raise RuntimeError(f"OCR processing failed: {e}") from e

    @retry(
        retry=retry_if_exception_type((HttpResponseError, ServiceRequestError)),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=120),
        reraise=True,
    )
    def _analyze_document_with_retry(self, data: bytes) -> list[OcrText]:
        """
        Analyze document with automatic retry on transient errors.

        Args:
            data: Document bytes

        Returns:
            List of extracted words

        Raises:
            HttpResponseError: On HTTP errors (429, 5xx) after retries
            ServiceRequestError: On connection errors after retries
        """
        file_stream = io.BytesIO(data)

        try:
            poller = self.client.begin_analyze_document(
                model_id=self.model_id,
                document=file_stream,
            )
            result = poller.result()
        except HttpResponseError as e:
            status_code = e.status_code
            if status_code in {429, 500, 502, 503, 504}:
                logger.warning(
                    f"Transient error (HTTP {status_code}): {e.message}. Retrying..."
                )
                raise  # Let tenacity handle the retry
            else:
                logger.error(f"HTTP error {status_code}: {e.message}")
                raise RuntimeError(f"Azure API error: {e.message}") from e
        except ServiceRequestError as e:
            logger.warning(f"Service request error: {e}. Retrying...")
            raise  # Let tenacity handle the retry

        # Extract words from all pages
        ocr_results: list[OcrText] = []

        if not result.pages:
            logger.warning("No pages found in document")
            return ocr_results

        for page in result.pages:
            page_number = page.page_number

            # Extract words from the page
            if not page.words:
                logger.debug(f"No words found on page {page_number}")
                continue

            for word in page.words:
                confidence = word.confidence if word.confidence is not None else 0.0

                ocr_results.append(
                    OcrText(
                        text=word.content,
                        confidence=confidence,
                        page=page_number,
                    )
                )

        logger.info(
            f"Extracted {len(ocr_results)} words from {len(result.pages)} page(s)"
        )
        return ocr_results
