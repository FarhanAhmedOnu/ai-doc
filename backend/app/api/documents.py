import shutil
import uuid
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import get_session
from app.models import Document

router = APIRouter(prefix="/documents", tags=["documents"])
settings = get_settings()


@router.post("", status_code=201)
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
    # We use the UUID to avoid filename collisions/overwrites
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

    return {
        "id": doc_id,
        "original_filename": file.filename,
        "file_type": db_doc.file_type,
        "status": "pending",
        "message": "File uploaded successfully."
    }