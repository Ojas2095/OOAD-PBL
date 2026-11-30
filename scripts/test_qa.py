import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from diris.db.models import User
from diris.db.session import SessionLocal
from diris.services.qa import answer_question


def test():
    with SessionLocal() as db:
        user = db.query(User).filter(User.email == "admin@diris.local").first()
        question = "What are the three models used in Object-Oriented Modeling and Design and what does each capture?"
        print("Question:", question)
        ans = answer_question(db, user, question, top_k=10)
        print("\n=== ANSWER ===")
        print(ans.answer)
        print(f"\nAnswered: {ans.answered}, Confidence: {ans.confidence}")
        print("\nCitations:")
        for c in ans.citations:
            print(f" - [{c.document_name} § {c.section} (chunk {c.chunk_index})]")
            print(f"   \"{c.snippet[:150]}...\"\n")


if __name__ == "__main__":
    test()
