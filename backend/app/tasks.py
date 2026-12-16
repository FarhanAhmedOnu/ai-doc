import time
import logging
from app.queue import huey
from app.db import SessionLocal
from app.models import Document

logger = logging.getLogger(__name__)

@huey.task()
def process_document(doc_id: str):
    logger.info(f"Background task started: {doc_id}")
    with SessionLocal() as session:
        doc = session.query(Document).filter(Document.id == doc_id).first()
        if not doc:
            logger.error(f"Document not found in DB: {doc_id}")
            return
        
        # Update status so the API can show progress
        doc.status = "processing"
        session.commit()
        
        # Simulating heavy OCR/AI work (3 seconds)
        time.sleep(3)
        
        doc.status = "completed"
        session.commit()
        logger.info(f"Background task finished: {doc_id}")