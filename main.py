from fastapi import FastAPI
from app.api.routes import router as api_router
from app.db import Base, engine
from app.logger import logger
from app.config import settings
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from app.services.processor import INCOMING
from app.services.processor import process_file
from sqlalchemy.orm import Session
from app.db import SessionLocal
import asyncio
import os

app = FastAPI(title=settings.APP_NAME)
app.include_router(api_router)


@app.on_event("startup")
async def startup_event():
    # create DB tables
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables ensured")

    # run a quick scan of incoming dir
    scheduler = AsyncIOScheduler()

    def scan_and_queue():
        db: Session = SessionLocal()
        try:
            for f in os.listdir(str(INCOMING)):
                p = INCOMING / f
                if p.is_file():
                    # idempotency: ensure not already processed by checking filename exists in invoices
                    from app import crud
                    # crude check
                    existing = db.query("invoices").filter_by(source_filename=f).first() if False else None
                    # Always process — processing code checks duplicates
                    logger.info("Scheduler found file: %s", p)
                    asyncio.get_event_loop().create_task(async_process(p))
        finally:
            db.close()

    async def async_process(p):
        db = SessionLocal()
        try:
            process_file(p, db)
        finally:
            db.close()

    scheduler.add_job(scan_and_queue, 'interval', seconds=settings.SCHEDULER_INTERVAL_SECONDS)
    scheduler.start()
    logger.info("Scheduler started")


@app.on_event("shutdown")
def shutdown_event():
    logger.info("Shutting down")
