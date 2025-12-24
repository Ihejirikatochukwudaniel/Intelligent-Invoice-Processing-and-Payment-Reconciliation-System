from pathlib import Path
from app.config import settings
from app.services.ocr_service import extract_fields
from app.logger import logger
from app import crud, models
from sqlalchemy.orm import Session
from datetime import datetime
import shutil
from dateutil import parser as dateparser

INCOMING = Path(settings.INVOICES_DIR)
PROCESSED = Path(settings.PROCESSED_DIR)
FAILED = Path(settings.FAILED_DIR)

for d in [INCOMING, PROCESSED, FAILED]:
    d.mkdir(parents=True, exist_ok=True)


def safe_move(src: Path, dest_dir: Path):
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / src.name
    # avoid overwrite
    if dest.exists():
        dest = dest.with_name(f"{dest.stem}_{int(datetime.utcnow().timestamp())}{dest.suffix}")
    shutil.move(str(src), str(dest))
    return dest


def validate_and_persist(db: Session, fields: dict, filename: str):
    # basic validation
    errors = []
    invoice_number = fields.get("invoice_number")
    total_amount = fields.get("total_amount")
    invoice_date_raw = fields.get("invoice_date_raw")
    due_date_raw = fields.get("due_date_raw")

    if not invoice_number:
        errors.append("Missing invoice number")
    if total_amount is None or (isinstance(total_amount, (int, float)) and total_amount <= 0):
        errors.append("Invalid or missing total amount")

    # parse dates
    invoice_date = None
    due_date = None
    try:
        if invoice_date_raw:
            invoice_date = dateparser.parse(invoice_date_raw).date()
    except Exception:
        errors.append("Invalid invoice date")
    try:
        if due_date_raw:
            due_date = dateparser.parse(due_date_raw).date()
    except Exception:
        due_date = None

    # uniqueness
    existing = None
    if invoice_number:
        existing = crud.get_invoice_by_number(db, invoice_number)
        if existing:
            errors.append("Duplicate invoice number")

    status = "VALID" if not errors else "FAILED_VALIDATION"

    inv_data = {
        "invoice_number": invoice_number or f"UNKNOWN-{int(datetime.utcnow().timestamp())}",
        "vendor_name": fields.get("vendor_name"),
        "invoice_date": invoice_date,
        "due_date": due_date,
        "total_amount": fields.get("total_amount"),
        "status": status,
        "source_filename": filename,
    }

    inv = crud.create_invoice(db, inv_data)

    if errors:
        crud.create_log(db, inv.id, filename, "validation", "; ".join(errors), success=False)
    else:
        crud.create_log(db, inv.id, filename, "validation", "passed", success=True)

    return inv, errors


def process_file(path: Path, db: Session):
    logger.info("Processing file: %s", path)
    try:
        fields = extract_fields(path)
        crud.create_log(db, None, path.name, "ocr", "ocr_completed")
        inv, errors = validate_and_persist(db, fields, path.name)
        if inv.status == "VALID":
            dest = safe_move(path, PROCESSED)
            logger.info("Moved %s to processed: %s", path, dest)
        else:
            dest = safe_move(path, FAILED)
            logger.warning("Moved %s to failed: %s", path, dest)
        return inv, errors
    except Exception as e:
        logger.exception("Processing failed for %s: %s", path, e)
        crud.create_log(db, None, path.name, "processing", str(e), success=False)
        safe_move(path, FAILED)
        return None, [str(e)]
