from __future__ import annotations

import secrets
from pathlib import Path
from typing import Dict, Any, Optional

from pypdf import PdfReader, PdfWriter


class PDFDocument:
    """Model representing a PDF document with form fields and metadata."""
    
    def __init__(self, file_path: Path, filename: str):
        self.file_path = file_path
        self.filename = filename
        self._fields: Optional[Dict[str, Any]] = None
    
    @property
    def exists(self) -> bool:
        """Check if the PDF file exists."""
        return self.file_path.exists()
    
    @property
    def fields(self) -> Dict[str, Any]:
        """Extract and cache form fields from the PDF."""
        if self._fields is None:
            self._fields = self._extract_fields()
        return self._fields
    
    def _extract_fields(self) -> Dict[str, Any]:
        """Extract form fields from the PDF."""
        if not self.exists:
            return {}
        
        try:
            reader = PdfReader(str(self.file_path))
            fields = reader.get_form_text_fields()
            return fields or {}
        except Exception:
            try:
                reader = PdfReader(str(self.file_path))
                fields = reader.get_fields() or {}
                return fields
            except Exception:
                return {}
    
    def fill_fields(self, values: Dict[str, str], output_dir: Path) -> Path:
        """Fill form fields and return path to filled PDF."""
        reader = PdfReader(str(self.file_path))
        writer = PdfWriter()
        writer.append_pages_from_reader(reader)
        
        # Set field values
        for field_name, value in values.items():
            try:
                writer.update_page_form_field_values(writer.pages[0], {field_name: value})
            except Exception:
                try:
                    writer.update_page_form_field_values(writer.pages[0], {field_name: value})
                except Exception:
                    pass
        
        # Generate output filename
        output_name = f"filled_{secrets.token_hex(4)}_{self.filename}"
        output_path = output_dir / output_name
        
        with output_path.open("wb") as fp:
            writer.write(fp)
        
        return output_pathin
    
    @classmethod
    def from_upload(cls, file_path: Path) -> PDFDocument:
        """Create PDFDocument from uploaded file."""
        return cls(file_path, file_path.name)
    
    @classmethod
    def from_output(cls, file_path: Path, filename: str) -> PDFDocument:
        """Create PDFDocument from output file."""
        return cls(file_path, filename)