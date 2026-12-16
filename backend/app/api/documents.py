import shutil
import uuid
from pathlib import Path
from typing import List

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import get_session
from app.models import Document

router = APIRouter(prefix="/documents", tags=["documents"])
settings = get_settings()


# Pydantic schema for clean API responses
class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    original_filename: str
    file_type: str
    status: str


@router.post("", status_code=201, response_model=DocumentResponse)
def upload_document(
    file: UploadFile = File(...),
    session: Session = Depends(get_session)
):
    # 1. Validate file type
    allowed_extensions = {".pdf", ".jpg", ".jpeg", ".png", ".tiff", ".xlsx", ".xls", ".csv"}
    suffix = Path(file.filename).suffix.lower()
    
    if suffix not in allowed_extensions:
        raise HTTPException(status_code=400, detail=f"Unsupported file type: {suffix}")

    # 2. Generate an ID and create the upload folder
    doc_id = str(uuid.uuid4())
    upload_dir = Path(settings.data_dir) / "uploads"
    upload_dir.mkdir(parents=True, exist_ok=True)

    # 3. Save the file to disk
    file_path = upload_dir / f"{doc_id}{suffix}"
    with file_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # 4. Save record to database
    db_doc = Document(
        id=doc_id,
        original_filename=file.filename,
        file_type=suffix.lstrip("."),
        status="pending"
    )
    session.add(db_doc)
    session.commit()

    return db_doc


@router.get("", response_model=List[DocumentResponse])
def list_documents(session: Session = Depends(get_session)):
    """List all uploaded documents, newest first."""
    docs = session.query(Document).order_by(Document.created_at.desc()).all()
    return docs


@router.get("/{doc_id}", response_model=DocumentResponse)
def get_document(doc_id: str, session: Session = Depends(get_session)):
    """Get a single document by its ID."""
    doc = session.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc