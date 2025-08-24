from __future__ import annotations

from pathlib import Path

from flask import Flask

from controllers.pdf_controller import PDFController

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
OUTPUT_DIR = BASE_DIR / "output"
KEYS_DIR = BASE_DIR / "keys"

app = Flask(__name__, template_folder="views/templates")
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB
app.config["UPLOAD_FOLDER"] = str(UPLOAD_DIR)

# Initialize controller
pdf_controller = PDFController(UPLOAD_DIR, OUTPUT_DIR, KEYS_DIR)

# Ensure directories exist
def ensure_dirs():
    for d in (UPLOAD_DIR, OUTPUT_DIR, KEYS_DIR):
        d.mkdir(parents=True, exist_ok=True)

# Routes
@app.route("/")
def index():
    return pdf_controller.index()

@app.route("/upload", methods=["POST"])
def upload():
    return pdf_controller.upload()

@app.route("/editor/<filename>")
def editor(filename: str):
    return pdf_controller.editor(filename)

@app.route("/fill/<filename>", methods=["POST"])
def fill_pdf(filename: str):
    return pdf_controller.fill_pdf(filename)

@app.route("/sign", methods=["POST"])
def sign_pdf():
    return pdf_controller.sign_pdf()

@app.route("/view/<path:filepath>")
def view_pdf(filepath: str):
    return pdf_controller.view_pdf(filepath)

if __name__ == "__main__":
    ensure_dirs()
    app.run(host="127.0.0.1", port=5001, debug=True)