"""Persistent Chroma indexing and semantic retrieval."""

from collections import defaultdict
from pathlib import Path
from langchain_chroma import Chroma
from .config import Settings


def build_vectorstore(settings: Settings, chunks, embeddings, rebuild: bool = True) -> Chroma:
    # Chroma persists vectors on disk, allowing later runs to reuse the index.
    settings.chroma_dir.mkdir(parents=True, exist_ok=True)
    if rebuild:
        try:
            # Delete the old collection first so repeated runs do not duplicate chunks.
            Chroma(
                collection_name=settings.collection_name,
                embedding_function=embeddings,
                persist_directory=str(settings.chroma_dir),
            ).delete_collection()
        except Exception:
            # A first run has no collection to delete; creation can continue normally.
            pass
        return Chroma.from_documents(
            documents=chunks,
            embedding=embeddings,
            collection_name=settings.collection_name,
            persist_directory=str(settings.chroma_dir),
        )
    return Chroma(
        collection_name=settings.collection_name,
        embedding_function=embeddings,
        persist_directory=str(settings.chroma_dir),
    )


def retrieve_and_rank(vectorstore: Chroma, topic: str, top_k: int = 50):
    # Retrieval returns chunks, while the workflow needs papers. Count chunk hits
    # by source so papers matching in multiple places rank higher.
    chunks = vectorstore.similarity_search(topic, k=top_k)
    counts = defaultdict(int)
    for document in chunks:
        source = document.metadata.get("source")
        if source:
            counts[source] += 1
    ranked = sorted(counts, key=counts.get, reverse=True)
    return chunks, ranked
