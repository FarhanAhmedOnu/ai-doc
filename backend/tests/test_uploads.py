import io
from fastapi.testclient import TestClient
from app.main import app

from app.db import SessionLocal
from app.models import Document

from unittest.mock import patch

client = TestClient(app)


def test_upload_csv_success():
    """Upload a dummy CSV file and check if it succeeds."""
    file_content = b"id,name\n1,test"
    # FastAPI test client simulates a file upload
    files = {"file": ("test.csv", io.BytesIO(file_content), "text/csv")}
    
    response = client.post("/api/v1/documents", files=files)
    
    assert response.status_code == 201
    data = response.json()
    assert data["original_filename"] == "test.csv"
    assert data["file_type"] == "csv"
    assert data["status"] == "pending"
    assert "id" in data


def test_upload_unsupported_file_fails():
    """Ensure we block unsupported files like .exe"""
    file_content = b"malicious code"
    files = {"file": ("virus.exe", io.BytesIO(file_content), "application/octet-stream")}
    
    response = client.post("/api/v1/documents", files=files)
    
    assert response.status_code == 400
    assert "Unsupported file type" in response.json()["detail"]


def test_list_documents():
    # Upload one first
    files = {"file": ("list_test.csv", io.BytesIO(b"a,b"), "text/csv")}
    client.post("/api/v1/documents", files=files)

    response = client.get("/api/v1/documents")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    # Check if our file is in the list
    assert any(d["original_filename"] == "list_test.csv" for d in data)


def test_get_single_document():
    # Upload one and get its ID
    files = {"file": ("single_test.csv", io.BytesIO(b"a,b"), "text/csv")}
    upload_resp = client.post("/api/v1/documents", files=files)
    doc_id = upload_resp.json()["id"]

    response = client.get(f"/api/v1/documents/{doc_id}")
    assert response.status_code == 200
    assert response.json()["id"] == doc_id


def test_get_missing_document_returns_404():
    # Use a fake UUID
    fake_id = "00000000-0000-0000-0000-000000000000"
    response = client.get(f"/api/v1/documents/{fake_id}")
    assert response.status_code == 404
    assert "Document not found" in response.json()["detail"]

def test_background_task_updates_db():
    """Prove the background task actually changed the DB status to completed."""
    
    # We mock the LLM call so the test runs instantly without needing LM Studio
    with patch("app.extractors.chat") as mock_chat:
        mock_chat.return_value = '{"invoice_number": "123", "total": 500}'
        
        files = {"file": ("bg_test.csv", io.BytesIO(b"id,name\n1,test"), "text/csv")}
        resp = client.post("/api/v1/documents", files=files)
        doc_id = resp.json()["id"]

        with SessionLocal() as session:
            doc = session.query(Document).filter(Document.id == doc_id).first()
            assert doc.status == "completed"
            # Verify the extracted data was saved!
            assert doc.extracted_data is not None
            assert doc.extracted_data.get("invoice_number") == "123"