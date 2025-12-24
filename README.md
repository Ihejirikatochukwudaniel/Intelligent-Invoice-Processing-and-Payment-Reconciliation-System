# 🧾 Intelligent Invoice Processing Automation System

A production-ready, enterprise-grade invoice processing system built with FastAPI, SQLite, and OCR technology. Automatically extracts, validates, and manages invoice data with robust error handling and comprehensive audit trails.

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 🌟 Features

### Core Capabilities
- **🔄 Automated File Monitoring**: Continuously watches incoming folder for new invoices
- **📄 Multi-Format Support**: Processes PDF, PNG, JPG, and JPEG files
- **🤖 Intelligent OCR**: Extracts invoice data using Tesseract OCR with smart parsing
- **✅ Data Validation**: Validates invoice numbers, amounts, dates, and vendor information
- **🗄️ Robust Database**: SQLite with SQLAlchemy ORM for reliable data persistence
- **📊 Real-Time Reporting**: Generate comprehensive summaries and analytics
- **📝 Complete Audit Trail**: Track every processing step with detailed logs
- **⚡ Asynchronous Processing**: Background task execution for optimal performance

### Technical Highlights
- **Clean Architecture**: Separation of concerns with service layer pattern
- **RESTful API**: Well-documented endpoints with Pydantic validation
- **Error Handling**: Comprehensive exception handling with graceful fallbacks
- **Idempotent Operations**: Safe retry mechanisms for failed processes
- **Production-Ready**: Logging, monitoring, and error recovery built-in

---

## 📋 Table of Contents

- [Architecture](#architecture)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [API Documentation](#api-documentation)
- [Database Schema](#database-schema)
- [Development](#development)
- [Testing](#testing)
- [Deployment](#deployment)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)

---

## 🏗️ Architecture

### System Design

```
┌─────────────────┐
│  File Monitor   │──► Watches /invoices/incoming
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   OCR Service   │──► Extracts invoice data
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Validation Svc  │──► Validates extracted data
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  SQLite DB      │──► Stores processed invoices
└─────────────────┘
```

### Project Structure

```
invoice-processing-system/
│
├── main.py                      # Application entry point
├── requirements.txt             # Python dependencies
├── .env                         # Environment configuration
├── invoice_system.db            # SQLite database
│
├── app/
│   ├── __init__.py
│   ├── config.py               # Configuration settings
│   ├── database.py             # Database setup
│   ├── models.py               # SQLAlchemy models
│   ├── schemas.py              # Pydantic schemas
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── ocr_service.py      # OCR extraction logic
│   │   ├── validation_service.py   # Data validation
│   │   └── file_monitor.py     # File system monitoring
│   │
│   └── utils/
│       ├── __init__.py
│       └── logger.py           # Logging configuration
│
├── invoices/
│   ├── incoming/               # Drop invoices here
│   ├── processed/              # Successfully processed
│   └── failed/                 # Failed validation
│
├── logs/
│   └── invoice_system.log      # Application logs
│
└── tests/
    ├── __init__.py
    ├── test_api.py
    ├── test_ocr.py
    └── test_validation.py
```

---

## 🚀 Installation

### Prerequisites

- Python 3.9 or higher
- Tesseract OCR
- pip package manager

### Step 1: Install Tesseract OCR

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install tesseract-ocr
```

**macOS:**
```bash
brew install tesseract
```

**Windows:**
Download from [Tesseract GitHub](https://github.com/UB-Mannheim/tesseract/wiki)

### Step 2: Clone Repository

```bash
git clone https://github.com/yourusername/invoice-processing-system.git
cd invoice-processing-system
```

### Step 3: Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Create Required Directories

```bash
mkdir -p invoices/incoming invoices/processed invoices/failed logs
```

### Step 6: Configure Environment

Create `.env` file:

```env
# Application Settings
APP_NAME=Invoice Processing System
DEBUG=True
HOST=0.0.0.0
PORT=8000

# Database
DATABASE_URL=sqlite:///./invoice_system.db

# File Processing
INCOMING_FOLDER=./invoices/incoming
PROCESSED_FOLDER=./invoices/processed
FAILED_FOLDER=./invoices/failed

# OCR Configuration
OCR_LANGUAGE=eng
OCR_CONFIG=--oem 3 --psm 6

# Monitoring
FILE_MONITOR_INTERVAL=10

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/invoice_system.log
```

---

## ⚙️ Configuration

### OCR Settings

The system uses Tesseract OCR with configurable parameters:

- **OCR_LANGUAGE**: Language code (eng, fra, deu, etc.)
- **OCR_CONFIG**: Tesseract configuration string
  - `--oem 3`: Use LSTM OCR engine
  - `--psm 6`: Assume uniform block of text

### File Monitoring

- **FILE_MONITOR_INTERVAL**: Seconds between folder checks (default: 10)
- Supported formats: PDF, PNG, JPG, JPEG
- Max file size: 10MB (configurable)

### Database

SQLite configuration with connection pooling:
- Auto-creates tables on startup
- Connection recycling every 3600 seconds
- Thread-safe operations

---

## 💻 Usage

### Starting the Server

```bash
python main.py
```

Or with uvicorn directly:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Accessing the API

- **API Base URL**: `http://localhost:8000`
- **Interactive Docs**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

### Processing Invoices

#### Method 1: File Drop (Automatic)

Simply copy invoice files to the incoming folder:

```bash
cp my_invoice.pdf invoices/incoming/
```

The system automatically detects and processes the file.

#### Method 2: API Upload

```bash
curl -X POST "http://localhost:8000/invoices/upload" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@invoice.pdf"
```

#### Method 3: Using Python

```python
import requests

url = "http://localhost:8000/invoices/upload"
files = {"file": open("invoice.pdf", "rb")}
response = requests.post(url, files=files)
print(response.json())
```

---

## 📚 API Documentation

### Upload Invoice

**POST** `/invoices/upload`

Upload an invoice file for processing.

**Request:**
- Content-Type: `multipart/form-data`
- Body: file (PDF, PNG, JPG)

**Response:**
```json
{
  "id": 1,
  "filename": "invoice_001.pdf",
  "status": "PENDING",
  "message": "Invoice uploaded successfully and queued for processing"
}
```

### Get All Invoices

**GET** `/invoices`

Retrieve list of invoices with optional filtering.

**Parameters:**
- `status` (optional): Filter by status (PENDING, PROCESSING, COMPLETED, FAILED_VALIDATION)
- `skip` (optional): Pagination offset (default: 0)
- `limit` (optional): Page size (default: 100)

**Response:**
```json
{
  "total": 50,
  "invoices": [
    {
      "id": 1,
      "filename": "invoice_001.pdf",
      "invoice_number": "INV-2024-001",
      "vendor_name": "Acme Corp",
      "invoice_date": "2024-01-15T00:00:00",
      "due_date": "2024-02-15T00:00:00",
      "total_amount": "1500.00",
      "status": "COMPLETED",
      "uploaded_at": "2024-01-15T10:30:00",
      "processed_at": "2024-01-15T10:30:15"
    }
  ]
}
```

### Get Single Invoice

**GET** `/invoices/{invoice_id}`

Retrieve specific invoice by ID.

**Response:**
```json
{
  "id": 1,
  "filename": "invoice_001.pdf",
  "invoice_number": "INV-2024-001",
  "vendor_name": "Acme Corp",
  "invoice_date": "2024-01-15T00:00:00",
  "due_date": "2024-02-15T00:00:00",
  "total_amount": "1500.00",
  "status": "COMPLETED",
  "error_message": null,
  "uploaded_at": "2024-01-15T10:30:00",
  "processed_at": "2024-01-15T10:30:15"
}
```

### Create Vendor

**POST** `/vendors`

Register a new vendor.

**Request:**
```json
{
  "name": "Acme Corporation",
  "email": "billing@acme.com",
  "phone": "+1-555-0123",
  "address": "123 Business St, City, State 12345"
}
```

**Response:**
```json
{
  "id": 1,
  "name": "Acme Corporation",
  "email": "billing@acme.com",
  "phone": "+1-555-0123",
  "address": "123 Business St, City, State 12345",
  "created_at": "2024-01-15T10:00:00"
}
```

### Get Summary Report

**GET** `/reports/summary`

Generate processing summary report.

**Parameters:**
- `start_date` (optional): ISO format date
- `end_date` (optional): ISO format date

**Response:**
```json
{
  "total_processed": 100,
  "valid_invoices": 85,
  "failed_invoices": 10,
  "pending_invoices": 5,
  "total_amount": 125000.50,
  "report_date": "2024-01-15T15:00:00"
}
```

### Get Processing Logs

**GET** `/logs/{invoice_id}`

Retrieve processing logs for specific invoice.

**Response:**
```json
[
  {
    "id": 1,
    "step": "OCR_EXTRACTION",
    "status": "COMPLETED",
    "message": "Data extracted successfully",
    "timestamp": "2024-01-15T10:30:10"
  },
  {
    "id": 2,
    "step": "VALIDATION",
    "status": "COMPLETED",
    "message": "Validation successful",
    "timestamp": "2024-01-15T10:30:12"
  }
]
```

---

## 🗄️ Database Schema

### Tables

#### invoices

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Primary key |
| filename | VARCHAR(255) | Original filename |
| invoice_number | VARCHAR(100) | Extracted invoice number (unique) |
| vendor_name | VARCHAR(255) | Vendor name |
| vendor_id | INTEGER | Foreign key to vendors |
| invoice_date | DATETIME | Invoice date |
| due_date | DATETIME | Payment due date |
| total_amount | VARCHAR(50) | Total amount |
| status | VARCHAR(50) | Processing status |
| error_message | TEXT | Error details |
| uploaded_at | DATETIME | Upload timestamp |
| processed_at | DATETIME | Processing completion timestamp |

**Status Values:**
- `PENDING`: Awaiting processing
- `PROCESSING`: Currently being processed
- `COMPLETED`: Successfully processed
- `FAILED_VALIDATION`: Validation failed

#### vendors

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Primary key |
| name | VARCHAR(255) | Vendor name (unique) |
| email | VARCHAR(255) | Contact email |
| phone | VARCHAR(50) | Contact phone |
| address | TEXT | Vendor address |
| created_at | DATETIME | Creation timestamp |

#### processing_logs

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Primary key |
| invoice_id | INTEGER | Foreign key to invoices |
| step | VARCHAR(100) | Processing step |
| status | VARCHAR(50) | Step status |
| message | TEXT | Log message |
| timestamp | DATETIME | Log timestamp |

---

## 🛠️ Development

### Running Tests

```bash
# Install test dependencies
pip install pytest pytest-cov httpx

# Run tests
pytest tests/ -v

# With coverage
pytest tests/ --cov=app --cov-report=html
```

### Code Quality

```bash
# Install development tools
pip install black flake8 mypy

# Format code
black app/ main.py

# Lint
flake8 app/ main.py

# Type checking
mypy app/ main.py
```

### Adding New Features

1. Create feature branch
2. Implement changes following existing patterns
3. Add tests
4. Update documentation
5. Submit pull request

---

## 🚢 Deployment

### Docker Deployment

Create `Dockerfile`:

```dockerfile
FROM python:3.9-slim

# Install Tesseract
RUN apt-get update && \
    apt-get install -y tesseract-ocr && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p invoices/incoming invoices/processed invoices/failed logs

EXPOSE 8000

CMD ["python", "main.py"]
```

Build and run:

```bash
docker build -t invoice-processor .
docker run -p 8000:8000 -v $(pwd)/invoices:/app/invoices invoice-processor
```

### Production Considerations

1. **Use PostgreSQL** instead of SQLite for better concurrency
2. **Add authentication** using OAuth2 or JWT
3. **Implement rate limiting** to prevent abuse
4. **Use Redis** for caching and task queue
5. **Enable HTTPS** with SSL certificates
6. **Set up monitoring** with Prometheus/Grafana
7. **Configure backup strategy** for database

---

## 🐛 Troubleshooting

### Common Issues

#### Tesseract Not Found

**Error:** `TesseractNotFoundError`

**Solution:**
```bash
# Ubuntu
sudo apt-get install tesseract-ocr

# macOS
brew install tesseract

# Set path in environment
export TESSDATA_PREFIX=/usr/share/tesseract-ocr/
```

#### Poor OCR Accuracy

**Solutions:**
1. Use higher quality images (300+ DPI)
2. Ensure good contrast
3. Try different OCR config: `--oem 1 --psm 6`
4. Install additional language packs

#### Database Locked

**Error:** `sqlite3.OperationalError: database is locked`

**Solution:**
- Increase timeout in database.py
- Consider PostgreSQL for production
- Reduce concurrent operations

#### File Not Processing

**Checks:**
1. Verify file is in incoming folder
2. Check file permissions
3. Review logs: `tail -f logs/invoice_system.log`
4. Ensure file monitor is running
5. Check file format is supported

---

## 📊 Performance Tips

1. **Batch Processing**: Process multiple files together
2. **Image Optimization**: Compress images before upload
3. **Database Indexing**: Already configured on key columns
4. **Caching**: Implement Redis for repeated queries
5. **Async Workers**: Use Celery for heavy processing

---

## 🔒 Security

- Validate all file uploads
- Implement authentication/authorization
- Sanitize extracted data
- Use environment variables for secrets
- Regular security audits
- Keep dependencies updated

---

## 📄 License

MIT License - see [LICENSE](LICENSE) file

---

## 🤝 Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create feature branch
3. Commit changes
4. Push to branch
5. Open Pull Request

---

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/invoice-processing-system/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/invoice-processing-system/discussions)
- **Email**: support@example.com

---

## 🙏 Acknowledgments

- FastAPI framework
- Tesseract OCR project
- SQLAlchemy team
- Open source community

---

## 📈 Roadmap

- [ ] Multi-language OCR support
- [ ] Machine learning for better extraction
- [ ] Email integration
- [ ] Cloud storage support (S3, Azure Blob)
- [ ] Real-time WebSocket updates
- [ ] Advanced reporting dashboard
- [ ] Export to accounting software

---

**Built with ❤️ using Python and FastAPI By TOCHUKWU**
