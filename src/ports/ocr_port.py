"""OCR port definition - domain interface."""

from typing import Protocol, TypedDict


class OcrText(TypedDict):
    """
    Represents extracted text with metadata.

    Attributes:
        text: The extracted text content (word)
        confidence: Confidence score (0.0-1.0), or 0.0 if unavailable
        page: Page number (1-indexed)
    """

    text: str
    confidence: float
    page: int


class OcrPort(Protocol):
    """
    Port interface for OCR operations.

    This defines the contract that any OCR adapter must implement.
    Follows hexagonal architecture principles for dependency inversion.
    """

    def is_ready(self) -> bool:
        """
        Check if the OCR service is ready and credentials are valid.

        Returns:
            True if service is ready, False otherwise
        """
        ...

    def extract_text_from_file(self, path: str) -> list[OcrText]:
        """
        Extract text from a file (image or document).

        Args:
            path: Absolute path to the file

        Returns:
            List of extracted text items with confidence and page info

        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If file format is unsupported
            RuntimeError: If OCR processing fails
        """
        ...

    def extract_text_from_bytes(
        self, data: bytes, *, file_ext: str = ".bin"
    ) -> list[OcrText]:
        """
        Extract text from raw bytes.

        Args:
            data: File content as bytes
            file_ext: File extension hint (e.g., '.pdf', '.jpg')

        Returns:
            List of extracted text items with confidence and page info

        Raises:
            ValueError: If file format is unsupported
            RuntimeError: If OCR processing fails
        """
        ...
