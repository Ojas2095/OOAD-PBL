"""Ingest the Object-Oriented Modeling and Design with UML book into DIRIS."""
import shutil
import sys
from pathlib import Path
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from diris.config import settings
from diris.db.models import Document, User
from diris.db.repositories import DocumentRepository
from diris.db.session import SessionLocal
from diris.services.processing import process_document

PDF_PATH = Path("Object-Oriented Modeling and Design with UML.pdf")


def main():
    if not PDF_PATH.exists():
        print(f"Error: {PDF_PATH} does not exist.")
        sys.exit(1)

    with SessionLocal() as db:
        user = db.query(User).filter(User.email == "admin@diris.local").first()
        if not user:
            print("Error: admin@diris.local user not found.")
            sys.exit(1)

        # 1. Stage file in uploads
        user_dir = settings.upload_dir / str(user.id)
        user_dir.mkdir(parents=True, exist_ok=True)
        stored_path = user_dir / f"{uuid4().hex}.pdf"
        print(f"Copying {PDF_PATH.name} to {stored_path}...")
        shutil.copyfile(PDF_PATH, stored_path)

        # 2. Create document record
        size_bytes = stored_path.stat().st_size
        doc = DocumentRepository(db).create(
            user_id=user.id,
            original_filename=PDF_PATH.name,
            stored_path=str(stored_path),
            content_type="application/pdf",
            size_bytes=size_bytes,
            metadata={"extension": ".pdf", "book": "OOAD with UML"},
        )
        print(f"Document created in DB (id={doc.id}). Starting processing...")
        doc_id = doc.id

    # 3. Process document (chunking, embedding, entity extraction)
    process_document(doc_id)

    with SessionLocal() as db:
        doc = db.get(Document, doc_id)
        from diris.db.models import Chunk, Entity, Relationship
        chunk_count = db.query(Chunk).filter(Chunk.document_id == doc_id).count()
        entity_count = db.query(Entity).filter(Entity.user_id == user.id).count()
        rel_count = db.query(Relationship).filter(Relationship.user_id == user.id).count()
        print(f"\nProcessing complete!")
        print(f"Status: {doc.status}")
        print(f"Chunks indexed: {chunk_count}")
        print(f"Entities in KG: {entity_count}")
        print(f"Relationships in KG: {rel_count}")


if __name__ == "__main__":
    main()
