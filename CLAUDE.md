# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Flask web application for PDF form filling and digital signing. Users upload PDFs, fill form fields through a web interface, and digitally sign documents using self-signed certificates.

## Development Commands

```bash
# Install dependencies
uv sync

# Run development server
python app.py
# or
uv run python app.py

# The app runs on http://127.0.0.1:5001
```

**Note:** No test suite or linting configuration is currently set up in this project.

## Architecture

**MVC Pattern:**
The application follows the Model-View-Controller pattern for better organization and maintainability.

**Core Flow:**
1. Upload PDF → Extract form fields → Edit fields → Fill PDF → Sign PDF
2. All operations return new files with random prefixes to avoid conflicts

**Directory Structure:**
- `app.py` - Flask application entry point with route definitions
- `models/` - Data models and PDF document representation
  - `pdf_model.py` - PDFDocument class for PDF operations
- `views/` - View layer (templates and presentation)
  - `templates/` - HTML templates with embedded JavaScript
- `controllers/` - Business logic controllers
  - `pdf_controller.py` - PDFController handling all PDF operations
- `services/` - Service layer for core business logic
  - `pdf_service.py` - PDF signing and validation
  - `certificate_service.py` - Certificate generation and management
- `uploads/` - Original uploaded PDFs
- `output/` - Filled and signed PDFs
- `keys/` - Auto-generated self-signed certificates for signing

**Component Responsibilities:**
- **Models**: PDFDocument handles form field extraction and filling
- **Controllers**: PDFController manages HTTP requests and responses
- **Services**: PDFService handles signing, CertificateService manages certs
- **Views**: HTML templates render user interface

**Routes:**
- `/` - Upload interface
- `/upload` - Handle file upload, redirect to editor
- `/editor/<filename>` - Form field editor with PDF preview
- `/fill/<filename>` - Fill PDF form fields (API endpoint)
- `/sign` - Sign PDF with generated certificate (API endpoint)
- `/view/<filepath>` - Serve PDFs from uploads or output directories

**Certificate Management:**
- Auto-generates RSA key pair and self-signed X.509 certificate on first run
- Certificates stored in `keys/dev_key.pem` and `keys/dev_cert.pem`  
- Uses pyHanko for PDF signing with proper signature metadata
- **Development only**: Self-signed certificates are not suitable for production use

**Configuration:**
- Maximum upload size: 10MB (configured in Flask app)
- Working directories (`uploads/`, `output/`, `keys/`) are auto-created on startup

**Dependencies:**
- Flask for web framework
- pypdf for PDF form field extraction and filling
- pyHanko for digital signature creation and validation
- cryptography for certificate generation

## File Naming Convention

- Uploaded files: `original_name.pdf`
- Filled files: `filled_{random_hex}_{original_name}.pdf`
- Signed files: `signed_{random_hex}_{filename}.pdf`