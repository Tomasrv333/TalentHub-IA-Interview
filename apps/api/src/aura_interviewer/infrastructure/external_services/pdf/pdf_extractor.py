"""
PDF Extractor Service (US09)
01. extract_text. Extrae texto plano de un PDF en bytes usando pypdf.
    Lanza ValidationException si el PDF está cifrado, corrupto o vacío.
"""

from __future__ import annotations

import io

import structlog
from pypdf import PdfReader
from pypdf.errors import PdfReadError

from aura_interviewer.core.exceptions import ValidationException

logger = structlog.get_logger(__name__)


class PdfExtractorService:
    """Extrae texto de un PDF recibido como bytes. Sin dependencias externas ni I/O de red."""

    def extract_text(self, content: bytes) -> str:
        """
        Extrae el texto de todas las páginas del PDF.

        Args:
            content: Bytes del archivo PDF.

        Returns:
            Texto extraído como string. Puede ser vacío si el PDF es de imágenes.

        Raises:
            ValidationException: Si los bytes no son un PDF válido o está cifrado.
        """
        if not content:
            raise ValidationException("El archivo PDF está vacío.")
        try:
            reader = PdfReader(io.BytesIO(content))
        except (PdfReadError, Exception) as exc:
            logger.warning("pdf_extractor.invalid_file", error=str(exc))
            raise ValidationException("El archivo no es un PDF válido o está cifrado.") from exc

        if reader.is_encrypted:
            raise ValidationException("El PDF está protegido con contraseña.")

        pages_text = []
        for page in reader.pages:
            try:
                pages_text.append(page.extract_text() or "")
            except Exception:
                pages_text.append("")

        return "\n".join(pages_text).strip()
