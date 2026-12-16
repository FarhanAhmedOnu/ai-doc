from app.db import SessionLocal
from app.models import Document


def test_can_insert_and_query_document():
    """Verify the table exists and we can do basic CRUD."""
    with SessionLocal() as session:
        # Clean up any leftover test data
        session.query(Document).filter(Document.original_filename == "pytest_test.pdf").delete()
        session.commit()

        # Insert a dummy document
        doc = Document(
            original_filename="pytest_test.pdf",
            file_type="pdf",
            status="pending"
        )
        session.add(doc)
        session.commit()

        # Query it back
        retrieved = session.query(Document).filter_by(original_filename="pytest_test.pdf").first()
        
        assert retrieved is not None
        assert retrieved.status == "pending"
        assert retrieved.extracted_data is None
        
        # Clean up
        session.delete(retrieved)
        session.commit()