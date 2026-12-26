import os

import chromadb
from openai import OpenAI

from src.ingest import (
    EMBEDDING_MODEL,
    CHROMA_DB_PATH,
    COLLECTION_NAME,
)


# --------------------------------------------------
# Retrieval configuration
# --------------------------------------------------

TOP_K = int(os.getenv("TOP_K", "5"))

SAFETY_DOCUMENT = "10-electrical-safety-checklist.md"


# --------------------------------------------------
# Database connection
# --------------------------------------------------

def open_collection():
    """Open an existing ChromaDB collection."""

    if not CHROMA_DB_PATH.is_dir():
        raise FileNotFoundError(
            "Vector database not found. "
            "Run python src/ingest.py first."
        )

    db_client = chromadb.PersistentClient(
        path=str(CHROMA_DB_PATH)
    )

    collection = db_client.get_collection(
        name=COLLECTION_NAME,
        embedding_function=None,
    )

    stored_model = (collection.metadata or {}).get(
        "embedding_model"
    )

    if stored_model != EMBEDDING_MODEL:
        raise ValueError("Embedding model mismatch.")

    return collection


# --------------------------------------------------
# Query embedding
# --------------------------------------------------

def embed_question(question):
    """Convert a user question into an embedding."""

    question = question.strip()

    if not question:
        raise ValueError("Question cannot be empty.")

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key or api_key == "your_api_key_here":
        raise ValueError(
            "OPENAI_API_KEY is missing from .env."
        )

    client = OpenAI(api_key=api_key)

    response = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=[question],
        encoding_format="float",
    )

    return response.data[0].embedding


# --------------------------------------------------
# Semantic retrieval
# --------------------------------------------------

def retrieve_chunks(collection, question, top_k=TOP_K):
    """Retrieve the most similar chunks from ChromaDB."""

    if top_k < 1:
        raise ValueError("top_k must be at least 1.")

    record_count = collection.count()

    if record_count == 0:
        return []

    query_embedding = embed_question(question)

    # Avoid requesting more results than available records.
    n_results = min(top_k, record_count)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results,
        include=[
            "documents",
            "metadatas",
            "distances",
        ],
    )

    chunks = []

    # ChromaDB returns a nested list for each query.
    for i, chunk_id in enumerate(results["ids"][0]):

        distance = float(results["distances"][0][i])

        chunks.append({
            "id": chunk_id,
            "text": results["documents"][0][i],
            "metadata": results["metadatas"][0][i],
            "distance": distance,
            "similarity": 1 - distance,
            "retrieval_type": "semantic",
        })

    return chunks


# --------------------------------------------------
# Safety retrieval
# --------------------------------------------------

def retrieve_safety_chunks(collection, semantic_chunks):
    """Retrieve safety information using metadata."""

    if not semantic_chunks:
        return []

    sources = sorted({
        chunk["metadata"]["source"]
        for chunk in semantic_chunks
    })

    # Retrieve safety sections from matched documents.
    results = collection.get(
        where={
            "$and": [
                {"source": {"$in": sources}},
                {"section": "Safety first"},
            ]
        },
        include=["documents", "metadatas"],
    )

    # Retrieve the general electrical safety procedure.
    electrical_safety = collection.get(
        where={
            "$and": [
                {"source": SAFETY_DOCUMENT},
                {
                    "section": {
                        "$in": [
                            "Safety first",
                            "Step-by-step diagnosis",
                        ]
                    }
                },
            ]
        },
        include=["documents", "metadatas"],
    )

    safety_chunks = {}

    for result in [results, electrical_safety]:

        for i, chunk_id in enumerate(result["ids"]):

            safety_chunks[chunk_id] = {
                "id": chunk_id,
                "text": result["documents"][i],
                "metadata": result["metadatas"][i],
                "distance": None,
                "similarity": None,
                "retrieval_type": "safety",
            }

    return list(safety_chunks.values())


# --------------------------------------------------
# Combined retrieval pipeline
# --------------------------------------------------

def retrieve_context(question, top_k=TOP_K):
    """Combine semantic and safety retrieval."""

    collection = open_collection()

    semantic_chunks = retrieve_chunks(
        collection, question, top_k
    )

    safety_chunks = retrieve_safety_chunks(
        collection, semantic_chunks
    )

    # Preserve semantic ranking and remove duplicates.
    combined_chunks = {
        chunk["id"]: chunk
        for chunk in semantic_chunks
    }

    for chunk in safety_chunks:
        combined_chunks.setdefault(
            chunk["id"], chunk
        )

    return {
        "question": question,
        "semantic_chunks": semantic_chunks,
        "safety_chunks": safety_chunks,
        "context_chunks": list(combined_chunks.values()),
    }


# --------------------------------------------------
# Command-line testing
# --------------------------------------------------

def main():
    """Test retrieval without generating an LLM answer."""

    print("HVAC Troubleshooting RAG Assistant")
    print("Retrieval testing mode")
    print("-" * 50)

    question = input("\nEnter your HVAC question: ").strip()

    if not question:
        print("Question cannot be empty.")
        return

    result = retrieve_context(question)

    print(f"\nQuestion: {question}")

    print("\nSEMANTIC RETRIEVAL")
    print("=" * 50)

    for rank, chunk in enumerate(
        result["semantic_chunks"], start=1
    ):
        metadata = chunk["metadata"]

        print(f"\nResult #{rank}")
        print(f"Source: {metadata['source']}")
        print(f"Title: {metadata['title']}")
        print(f"Section: {metadata['section']}")
        print(f"Distance: {chunk['distance']:.4f}")
        print(f"Similarity: {chunk['similarity']:.4f}")
        print(f"Content:\n{chunk['text']}")

    print("\nSAFETY RETRIEVAL")
    print("=" * 50)

    for chunk in result["safety_chunks"]:

        metadata = chunk["metadata"]

        print(
            f"\n[{metadata['title']} - "
            f"{metadata['section']}]"
        )

        print(chunk["text"])

    print("\nRETRIEVAL SUMMARY")
    print("=" * 50)

    semantic_count = len(result["semantic_chunks"])
    safety_count = len(result["safety_chunks"])
    context_count = len(result["context_chunks"])

    print(f"Semantic chunks: {semantic_count}")
    print(f"Safety chunks: {safety_count}")
    print(f"Unique context chunks: {context_count}")

    print("\nRetrieval completed successfully.")


if __name__ == "__main__":
    main()