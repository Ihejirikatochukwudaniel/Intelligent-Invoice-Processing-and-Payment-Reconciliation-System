from sqlalchemy.orm import Session
from app import models
from decimal import Decimal
from datetime import date

def get_vendor_by_name(db: Session, name: str):
    return db.query(models.Vendor).filter(models.Vendor.name == name).first()

def create_vendor(db: Session, name: str):
    v = models.Vendor(name=name)
    db.add(v)
    db.commit()
    db.refresh(v)
    return v

def create_invoice(db: Session, invoice_data: dict):
    inv = models.Invoice(**invoice_data)
    db.add(inv)
    db.commit()
    db.refresh(inv)
    return inv

def get_invoice_by_number(db: Session, invoice_number: str):
    return db.query(models.Invoice).filter(models.Invoice.invoice_number == invoice_number).first()

def get_invoices(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Invoice).offset(skip).limit(limit).all()

def get_invoice(db: Session, invoice_id: int):
    return db.query(models.Invoice).filter(models.Invoice.id == invoice_id).first()

def create_log(db: Session, invoice_id: int | None, filename: str | None, step: str, message: str, success: bool = True):
    log = models.ProcessingLog(invoice_id=invoice_id, filename=filename, step=step, message=message, success=success)
    db.add(log)
    db.commit()
    db.refresh(log)
    return log

def get_summary_for_date(db: Session, target_date: date):
    from sqlalchemy import func
    total = db.query(func.count(models.Invoice.id)).filter(func.date(models.Invoice.created_at) == target_date).scalar() or 0
    valid = db.query(func.count(models.Invoice.id)).filter(func.date(models.Invoice.created_at) == target_date, models.Invoice.status == "VALID").scalar() or 0
    failed = db.query(func.count(models.Invoice.id)).filter(func.date(models.Invoice.created_at) == target_date, models.Invoice.status == "FAILED_VALIDATION").scalar() or 0
    total_amount = db.query(func.coalesce(func.sum(models.Invoice.total_amount), 0)).filter(func.date(models.Invoice.created_at) == target_date).scalar() or 0
    return {
        "date": target_date,
        "total_processed": int(total),
        "valid": int(valid),
        "failed": int(failed),
        "total_amount": float(total_amount),
    }
