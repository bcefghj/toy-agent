#!/usr/bin/env python
"""
Initialise the RAG knowledge base from text files in data/knowledge_base/documents/.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pathlib import Path
from agents.rag_agent import RAGKnowledgeAgent


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start = end - overlap
    return [c.strip() for c in chunks if c.strip()]


def main():
    docs_dir = Path("data/knowledge_base/documents")
    if not docs_dir.exists():
        print(f"Documents directory not found: {docs_dir}")
        return

    agent = RAGKnowledgeAgent()
    if not agent.initialized:
        print("RAG agent failed to initialize. Check dependencies.")
        return

    files = sorted(docs_dir.glob("*.txt"))
    if not files:
        print("No .txt files found.")
        return

    all_docs = []
    for f in files:
        text = f.read_text(encoding="utf-8")
        chunks = chunk_text(text)
        for i, chunk in enumerate(chunks):
            all_docs.append({
                "content": chunk,
                "metadata": {"source": f.name, "chunk": i},
            })
        print(f"  {f.name}: {len(chunks)} chunks")

    result = agent.add_documents(all_docs)
    print(f"\nDone: {result}")


if __name__ == "__main__":
    main()
