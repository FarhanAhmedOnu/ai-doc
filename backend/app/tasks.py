import time
import logging
from pathlib import Path
from app.queue import huey
from app.db import SessionLocal
from app.models import Document
from app.config import get_settings
from app.extractors import extract_from_csv

logger = logging.getLogger(__name__)

@huey.task()
def process_document(doc_id: str):
    logger.info(f"Background task started: {doc_id}")
    settings = get_settings()
    
    with SessionLocal() as session:
        doc = session.query(Document).filter(Document.id == doc_id).first()
        if not doc:
            logger.error(f"Document not found in DB: {doc_id}")
            return
        
        doc.status = "processing"
        session.commit()
        
        # Find the file on disk
        file_path = Path(settings.data_dir) / "uploads" / f"{doc.id}.{doc.file_type}"
        
        try:
            extracted_data = {}
            if doc.file_type == "csv":
                # THIS IS THE IMPORTANT PART THAT WAS MISSING
                extracted_data = extract_from_csv(file_path)
            else:
                extracted_data = {"info": "Extraction for this file type coming in next step!"}

            # Save the extracted JSON to the database
            doc.extracted_data = extracted_data
            doc.status = "completed"
            session.commit()
            logger.info(f"Background task finished: {doc_id}")
            
        except Exception as e:
            logger.error(f"Task failed for {doc_id}: {e}")
            doc.status = "failed"
            doc.extracted_data = {"error": str(e)}
            session.commit()