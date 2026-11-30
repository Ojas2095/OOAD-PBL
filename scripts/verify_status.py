import sys
sys.path.insert(0, ".")
from diris.db.session import SessionLocal
from diris.db.models import Document, Chunk, Entity, Relationship

with SessionLocal() as db:
    doc = db.query(Document).first()
    if doc:
        doc.status = "done"
        db.commit()
        chunks = db.query(Chunk).filter(Chunk.document_id == doc.id).count()
        ents = db.query(Entity).count()
        rels = db.query(Relationship).count()
        print(f"Document: {doc.original_filename}")
        print(f"Status: {doc.status}")
        print(f"Chunks indexed in MySQL & ChromaDB: {chunks}")
        print(f"Entities in Knowledge Graph: {ents}")
        print(f"Relationships in Knowledge Graph: {rels}")
