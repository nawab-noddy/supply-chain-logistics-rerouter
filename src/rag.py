
# src/rag.py
import json
from pathlib import Path
from typing import List

from langchain_community.vectorstores import FAISS
from langchain_huggingface.embeddings import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

KB_PATH = Path(__file__).parents[1] / "data" / "logistics_knowledge_base.txt"

_embeddings: HuggingFaceEmbeddings | None = None
_vectorstore: FAISS | None = None
_documents = None
_embedding_unavailable = False


def _load_vectorstore() -> FAISS:
    global _vectorstore, _embeddings, _documents, _embedding_unavailable
    if _documents is None:
        if not KB_PATH.is_file():
            raise FileNotFoundError(f"Knowledge base not found at {KB_PATH}")

        text = KB_PATH.read_text(encoding="utf-8")
        splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
        _documents = splitter.create_documents([text])
    if _vectorstore is None and not _embedding_unavailable:
        if _embeddings is None:
            try:
                _embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
            except Exception:
                _embedding_unavailable = True
        if _embeddings is not None:
            try:
                _vectorstore = FAISS.from_documents(_documents, _embeddings)
            except Exception:
                _embedding_unavailable = True
    return _vectorstore


def retrieve_rules(query: str, k: int = 3) -> str:
    store = _load_vectorstore()
    if store is not None:
        docs = store.similarity_search(query, k=k)
    else:
        terms = set(query.lower().split())
        ranked = sorted(
            _documents,
            key=lambda doc: sum(term in doc.page_content.lower() for term in terms),
            reverse=True,
        )
        docs = ranked[:k]
    # Join with a newline for readability
    return "\n".join(d.page_content for d in docs)
