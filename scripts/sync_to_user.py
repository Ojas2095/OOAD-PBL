"""Sync all OOAD textbook data, chunks, knowledge graph, and ChromaDB vectors to ojaswee2095@gmail.com."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from diris.db.models import Chunk, Document, Entity, Relationship, User
from diris.db.session import SessionLocal
from diris.vectorstore import get_entity_index, get_vector_store


def sync():
    with SessionLocal() as db:
        u2 = db.query(User).filter(User.email == "ojaswee2095@gmail.com").first()
        if not u2:
            print("Error: user ojaswee2095@gmail.com not found")
            return

        # 1. Reassign Document 1, entities, relationships to u2
        doc = db.query(Document).filter(Document.id == 1).first()
        if doc:
            doc.user_id = u2.id
            print(f"Assigned document '{doc.original_filename}' to user {u2.email} (id={u2.id})")

        ents = db.query(Entity).all()
        for e in ents:
            e.user_id = u2.id

        rels = db.query(Relationship).all()
        for r in rels:
            r.user_id = u2.id

        db.commit()
        print(f"Updated {len(ents)} entities and {len(rels)} relationships to user {u2.id}")

        # 2. Update ChromaDB vector store for u2
        chunks = db.query(Chunk).filter(Chunk.document_id == 1).all()
        vs = get_vector_store()
        ids = [str(c.id) for c in chunks]
        texts = [c.content for c in chunks]
        metas = [
            {"user_id": u2.id, "document_id": doc.id, "chunk_index": c.chunk_index}
            for c in chunks
        ]
        vs.upsert(ids=ids, texts=texts, metadatas=metas)
        print(f"Upserted {len(chunks)} chunks into ChromaDB for user {u2.id}")

        # 3. Update ChromaDB entity index for u2
        ei = get_entity_index()
        e_ids = [str(e.id) for e in ents]
        e_texts = [f"{e.canonical_name}: {e.description or ''}" for e in ents]
        e_metas = [{"user_id": u2.id, "type": e.type, "name": e.canonical_name} for e in ents]
        ei.upsert(ids=e_ids, texts=e_texts, metadatas=e_metas)
        print(f"Upserted {len(ents)} entities into ChromaDB entity index for user {u2.id}")


if __name__ == "__main__":
    sync()
