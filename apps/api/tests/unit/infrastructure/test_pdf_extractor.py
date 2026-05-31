"""
Unit Tests — PdfExtractorService (US09)
Tests run in-process using real pypdf with synthetic PDF bytes.
"""

from __future__ import annotations

import io

import pytest

from aura_interviewer.infrastructure.external_services.pdf.pdf_extractor import PdfExtractorService
from aura_interviewer.core.exceptions import ValidationException


def _make_pdf_bytes(text: str = "Hello, World!") -> bytes:
    """Genera un PDF mínimo válido con el texto dado usando pypdf/reportlab approach."""
    # PDF manual mínimo que pypdf puede leer
    content = (
        b"%PDF-1.4\n"
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n"
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792]\n"
        b"/Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>\nendobj\n"
        b"4 0 obj\n<< /Length 44 >>\nstream\n"
        b"BT /F1 12 Tf 100 700 Td (Hello World) Tj ET\n"
        b"endstream\nendobj\n"
        b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n"
        b"xref\n0 6\n"
        b"0000000000 65535 f \n"
        b"0000000009 00000 n \n"
        b"0000000058 00000 n \n"
        b"0000000115 00000 n \n"
        b"0000000266 00000 n \n"
        b"0000000360 00000 n \n"
        b"trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n441\n%%EOF"
    )
    return content


class TestPdfExtractorService:
    def setup_method(self):
        self.service = PdfExtractorService()

    def test_invalid_bytes_raise_validation_exception(self):
        """Bytes que no son PDF lanzan ValidationException."""
        with pytest.raises(ValidationException, match="PDF"):
            self.service.extract_text(b"this is not a pdf at all")

    def test_empty_bytes_raise_validation_exception(self):
        """Bytes vacíos lanzan ValidationException."""
        with pytest.raises(ValidationException):
            self.service.extract_text(b"")

    def test_valid_pdf_returns_string(self):
        """PDF válido retorna un string (puede estar vacío si el PDF es de imágenes)."""
        pdf_bytes = _make_pdf_bytes()
        result = self.service.extract_text(pdf_bytes)
        assert isinstance(result, str)
