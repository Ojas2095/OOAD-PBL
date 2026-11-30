import json
import urllib.parse
import urllib.request


def test_api():
    data = urllib.parse.urlencode({"username": "admin@diris.local", "password": "password123"}).encode()
    req = urllib.request.Request("http://127.0.0.1:8081/auth/login", data=data)
    token = json.loads(urllib.request.urlopen(req).read().decode())["access_token"]

    qa_payload = json.dumps({"question": "What is the purpose of state diagrams in UML?"}).encode("utf-8")
    qa_req = urllib.request.Request(
        "http://127.0.0.1:8081/ask",
        data=qa_payload,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(qa_req) as resp:
        result = json.loads(resp.read().decode())
        print("\nAPI QA Response (/ask):")
        print(result["answer"])
        print("\nConfidence:", result["confidence"])
        print("Citations count:", len(result["citations"]))
        for c in result["citations"][:3]:
            print(f" - [{c['document_name']} § {c['section']}] (chunk {c['chunk_index']})")


if __name__ == "__main__":
    test_api()
