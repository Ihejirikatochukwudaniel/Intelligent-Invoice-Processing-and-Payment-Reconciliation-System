from fastapi import APIRouter, Depends, UploadFile, File, BackgroundTasks, HTTPException, Query
from sqlalchemy.orm import Session
from app.db import get_db
from app import crud
from app.schemas import UploadResponse, InvoiceOut, InvoiceCreate, VendorCreate, VendorOut, SummaryReport
from app.logger import logger
from pathlib import Path
from app.config import settings
from app.services.processor import process_file

router = APIRouter()

INCOMING = Path(settings.INVOICES_DIR)
INCOMING.mkdir(parents=True, exist_ok=True)

@router.post('/invoices/upload', response_model=UploadResponse)
async def upload_invoice(file: UploadFile = File(...), background_tasks: BackgroundTasks = None, db: Session = Depends(get_db)):
    if not file.filename.lower().endswith(('.pdf', '.png', '.jpg', '.jpeg')):
        raise HTTPException(status_code=400, detail="Unsupported file type")
    dest = INCOMING / file.filename
    # Save file
    with open(dest, 'wb') as f:
        content = await file.read()
        f.write(content)
    logger.info("Saved uploaded file: %s", dest)
    # schedule background processing
    background_tasks.add_task(process_file, dest, db)
    return UploadResponse(filename=file.filename, message="Queued for processing")

@router.get('/invoices', response_model=list[InvoiceOut])
def list_invoices(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    invs = crud.get_invoices(db, skip=skip, limit=limit)
    return invs

@router.get('/invoices/{invoice_id}', response_model=InvoiceOut)
def get_invoice(invoice_id: int, db: Session = Depends(get_db)):
    inv = crud.get_invoice(db, invoice_id)
    if not inv:
        raise HTTPException(status_code=404, detail="Invoice not found")
    return inv

@router.post('/vendors', response_model=VendorOut)
def create_vendor(v: VendorCreate, db: Session = Depends(get_db)):
    existing = crud.get_vendor_by_name(db, v.name)
    if existing:
        raise HTTPException(status_code=400, detail="Vendor already exists")
    return crud.create_vendor(db, v.name)

@router.get('/reports/summary', response_model=SummaryReport)
def report_summary(date: str = Query(None), db: Session = Depends(get_db)):
    from datetime import date as dtdate
    if date:
        target = dtdate.fromisoformat(date)
    else:
        target = dtdate.today()
    data = crud.get_summary_for_date(db, target)
    return data
