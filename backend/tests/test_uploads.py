import io
from fastapi.testclient import TestClient
from app.main import app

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