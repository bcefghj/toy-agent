"""
RAGKnowledgeAgent — retrieves from a local vector store (ChromaDB)
of corporate travel policies and answers using retrieved context.

Uses ChromaDB (lighter than Milvus) + sentence-transformers for embedding.
"""
import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

from agents.base import BaseAgent
from utils.llm_client import chat_completion
from config import RAG_CONFIG

logger = logging.getLogger(__name__)

try:
    import chromadb
    from sentence_transformers import SentenceTransformer
    RAG_AVAILABLE = True
except ImportError:
    RAG_AVAILABLE = False
    logger.warning("RAG deps not installed. Run: pip install chromadb sentence-transformers")


class RAGKnowledgeAgent(BaseAgent):
    def __init__(self, **kwargs):
        super().__init__(name="RAGKnowledgeAgent")
        self.initialized = False
        if not RAG_AVAILABLE:
            return

        model_path = RAG_CONFIG.get("embedding_model", "BAAI/bge-small-zh-v1.5")
        db_path = RAG_CONFIG.get("vector_db_path", "data/knowledge_base/vector_store")
        Path(db_path).mkdir(parents=True, exist_ok=True)

        try:
            self.embedder = SentenceTransformer(model_path)
            self.chroma = chromadb.PersistentClient(path=db_path)
            self.collection = self.chroma.get_or_create_collection(
                name="travel_knowledge",
                metadata={"hnsw:space": "cosine"},
            )
            self.initialized = True
            logger.info("RAG agent initialized (docs=%d)", self.collection.count())
        except Exception as e:
            logger.error("RAG init failed: %s", e)

    def add_documents(self, documents: List[Dict[str, str]]) -> Dict:
        if not self.initialized:
            return {"status": "error", "message": "Not initialized"}
        ids, texts, metas = [], [], []
        base = self.collection.count()
        for i, doc in enumerate(documents):
            ids.append(f"doc_{base + i}")
            texts.append(doc["content"])
            metas.append(doc.get("metadata", {}))

        embeddings = self.embedder.encode(texts).tolist()
        self.collection.add(ids=ids, documents=texts, embeddings=embeddings, metadatas=metas)
        return {"status": "success", "added": len(documents), "total": self.collection.count()}

    def search(self, query: str, top_k: int = 3) -> List[Dict]:
        if not self.initialized or self.collection.count() == 0:
            return []
        emb = self.embedder.encode(query).tolist()
        results = self.collection.query(query_embeddings=[emb], n_results=top_k)
        docs = []
        for doc, meta, dist in zip(
            results["documents"][0], results["metadatas"][0], results["distances"][0]
        ):
            docs.append({"content": doc, "metadata": meta, "distance": dist})
        return docs

    async def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        if not self.initialized:
            return {"status": "error", "answer": "RAG知识库未初始化，请安装依赖: pip install chromadb sentence-transformers"}

        context = input_data.get("context", {})
        query = context.get("rewritten_query", "")

        retrieved = self.search(query)
        if not retrieved:
            return {"status": "no_knowledge", "answer": "知识库中没有找到相关信息。"}

        knowledge = "\n\n".join(
            f"【知识片段{i+1}】\n{d['content']}" for i, d in enumerate(retrieved)
        )

        prompt = f"""你是商旅知识专家，严格基于知识库回答。

【用户问题】{query}

【知识库信息】
{knowledge}

如果知识库中没有答案，请直接说"知识库中没有相关信息"，不要编造。"""

        try:
            answer = await chat_completion([
                {"role": "system", "content": "你是商旅知识专家。"},
                {"role": "user", "content": prompt},
            ])
        except Exception as e:
            answer = f"检索到相关信息但生成答案失败: {e}"

        return {
            "status": "success",
            "query": query,
            "answer": answer,
            "retrieved_documents": [
                {"content": d["content"][:200], "metadata": d["metadata"]}
                for d in retrieved
            ],
        }
