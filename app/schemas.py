from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import date, datetime

class VendorCreate(BaseModel):
    name: str = Field(..., min_length=1)

class VendorOut(BaseModel):
    id: int
    name: str
    created_at: Optional[datetime]
    class Config:
        orm_mode = True

class InvoiceBase(BaseModel):
    invoice_number: Optional[str]
    vendor_name: Optional[str]
    invoice_date: Optional[date]
    due_date: Optional[date]
    total_amount: Optional[float]
    status: Optional[str]

class InvoiceCreate(InvoiceBase):
    invoice_number: str

class InvoiceOut(InvoiceBase):
    id: int
    source_filename: Optional[str]
    created_at: Optional[datetime]
    updated_at: Optional[datetime]
    class Config:
        orm_mode = True

class ProcessingLogOut(BaseModel):
    id: int
    invoice_id: Optional[int]
    filename: Optional[str]
    step: str
    message: Optional[str]
    success: bool
    created_at: Optional[datetime]
    class Config:
        orm_mode = True

class SummaryReport(BaseModel):
    date: date
    total_processed: int
    valid: int
    failed: int
    total_amount: float

class UploadResponse(BaseModel):
    filename: str
    message: str
