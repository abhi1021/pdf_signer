# PDF Signer (Flask + uv)

A minimal web app to upload, view, fill, and digitally sign PDFs.

- Upload a PDF
- Detect and fill AcroForm text fields (placeholders)
- Digitally sign the PDF using a development self-signed certificate (pyHanko)

## Requirements
- Python 3.10+
- uv (Python package/deps manager): https://github.com/astral-sh/uv

## Project structure
- app.py — Flask app
- templates/ — HTML pages (upload and editor)
- uploads/ — uploaded PDFs (gitignored)
- output/ — filled and signed PDFs (gitignored)
- keys/ — generated development key and certificate (gitignored)
- pyproject.toml — dependencies and project metadata

## Setup
1) From the project root, install dependencies:

   uv sync

2) Run the app:

   uv run python app.py

3) Open the app in your browser:

   http://127.0.0.1:5001

## Usage
1) Upload a PDF on the home page.
2) If the PDF contains AcroForm text fields, they’ll appear in the left panel.
3) Modify field values and click “Fill PDF” to generate a filled copy.
4) Click “Sign PDF” to sign the current document. A preview is shown on the right.

## API endpoints
- GET / — upload page
- POST /upload — upload a PDF (multipart/form-data, field name: file)
- GET /editor/<filename> — field editor + preview
- POST /fill/<filename> — JSON body: { "values": { fieldName: value, ... } }
  - Returns: { "filled": "<new-file-name.pdf>" }
- GET /view/<path> — serve a PDF from uploads/ or output/
- POST /sign — JSON body: { "filename": "<pdf-name>" }
  - Returns: { "signed": "<new-signed-file.pdf>", "valid": true|false }

## Notes
- Filling works for PDFs that expose AcroForm fields. If your PDF only has static text placeholders like {{NAME}} and no form fields, the app doesn’t yet overlay text on the pages. That can be added by generating a PDF overlay and merging it (e.g., with reportlab + pypdf). Open an issue if you’d like this added.
- The included signing setup generates a self-signed development certificate and key on first use under keys/ (dev_cert.pem, dev_key.pem). These are not trusted by default and are for development/testing only.
- For production-grade signatures, use a certificate from a trusted CA or an HSM, and configure pyHanko/keystore accordingly.
- The signature validity shown is a basic check and may require a proper trust store for full validation.

## Troubleshooting
- If uv warns about pyproject fields, ensure pyproject.toml does not include unsupported tool settings.
- If signing fails, check the keys/ directory was created and the dev cert/key exist. The app auto-creates them on first sign.
- If PDFs don’t show fields, verify the document has AcroForm fields. Many PDFs are purely static.

## Development
- The app runs with debug=True by default in app.py. For production, disable debug and run behind a proper WSGI/ASGI server.

## License
This project is provided as-is for demonstration purposes. Add a license if you plan to distribute.

