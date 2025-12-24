# Intelligent Invoice Processing Automation System

FastAPI backend for ingesting invoices from a local folder or via upload, performing OCR, extracting fields, validating, and storing results in SQLite.

Quick start

1. Install system dependency: Tesseract OCR must be installed and available on PATH.

2. Install Python requirements:

```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

3. Start the server:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Folders

- `invoices/incoming` - watched for files
- `invoices/processed` - moved here after successful processing
- `invoices/failed` - failed processing
- `data` - SQLite DB created here
- `logs` - processing logs

API

- POST `/invoices/upload` - multipart file upload (pdf, png, jpg)
- GET `/invoices` - list invoices
- GET `/invoices/{id}` - get invoice details
- POST `/vendors` - create vendor
- GET `/reports/summary` - daily summary (query param `date` as ISO date optional)

Notes

- The OCR relies on `pytesseract` and `pdf2image`. For PDFs, `poppler` may be required (pdf2image dependency).
- Tables are auto-created on startup.

 By Tochukwu