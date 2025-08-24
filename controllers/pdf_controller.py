from __future__ import annotations

from pathlib import Path
from typing import Dict, Any

from flask import render_template, request, redirect, url_for, send_file, jsonify
from werkzeug.utils import secure_filename

from models.pdf_model import PDFDocument
from services.pdf_service import PDFService


class PDFController:
    """Controller handling PDF-related routes and operations."""
    
    def __init__(self, upload_dir: Path, output_dir: Path, keys_dir: Path = None):
        self.upload_dir = upload_dir
        self.output_dir = output_dir
        if keys_dir is None:
            keys_dir = upload_dir.parent / "keys"
        self.pdf_service = PDFService(keys_dir)
    
    def index(self):
        """Render the upload page."""
        self._ensure_dirs()
        return render_template("index.html")
    
    def upload(self):
        """Handle PDF file upload."""
        self._ensure_dirs()
        if "file" not in request.files:
            return redirect(url_for("index"))
        
        f = request.files["file"]
        if f.filename == "" or not self._allowed_file(f.filename):
            return redirect(url_for("index"))
        
        filename = secure_filename(f.filename)
        dest = self.upload_dir / filename
        f.save(dest)
        return redirect(url_for("editor", filename=filename))
    
    def editor(self, filename: str):
        """Render the PDF editor with form fields."""
        file_path = self.upload_dir / filename
        if not file_path.exists():
            return redirect(url_for("index"))
        
        pdf_doc = PDFDocument.from_upload(file_path)
        return render_template("editor.html", filename=filename, fields=pdf_doc.fields)
    
    def fill_pdf(self, filename: str):
        """Fill PDF form fields via API."""
        payload: Dict[str, Any] = request.json or {}
        values: Dict[str, str] = payload.get("values", {})
        
        file_path = self.upload_dir / filename
        if not file_path.exists():
            return jsonify({"error": "file not found"}), 404
        
        try:
            pdf_doc = PDFDocument.from_upload(file_path)
            output_path = pdf_doc.fill_fields(values, self.output_dir)
            return jsonify({"filled": output_path.name})
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    
    def sign_pdf(self):
        """Sign PDF with certificate via API."""
        data = request.json or {}
        filename = data.get("filename")
        if not filename:
            return jsonify({"error": "filename required"}), 400
        
        # Try output directory first, then uploads
        input_path = self.output_dir / filename
        if not input_path.exists():
            input_path = self.upload_dir / filename
            if not input_path.exists():
                return jsonify({"error": "file not found"}), 404
        
        try:
            signed_path, is_valid = self.pdf_service.sign_pdf(input_path, self.output_dir)
            return jsonify({"signed": signed_path.name, "valid": is_valid})
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    
    def view_pdf(self, filepath: str):
        """Serve PDF files from uploads or output directories."""
        candidate_paths = [self.output_dir / filepath, self.upload_dir / filepath]
        for p in candidate_paths:
            if p.exists():
                return send_file(str(p), mimetype="application/pdf")
        return "Not found", 404
    
    def _allowed_file(self, filename: str) -> bool:
        """Check if file extension is allowed."""
        ALLOWED_EXTENSIONS = {"pdf"}
        return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    
    def _ensure_dirs(self):
        """Ensure upload and output directories exist."""
        for d in (self.upload_dir, self.output_dir):
            d.mkdir(parents=True, exist_ok=True)