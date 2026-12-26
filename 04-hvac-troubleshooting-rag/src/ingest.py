import os
import re
from pathlib import Path

import chromadb
from dotenv import load_dotenv
from openai import OpenAI


# --------------------------------------------------
# Project paths and configuration
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
DOCS_DIR = BASE_DIR / "data" / "docs"

load_dotenv(BASE_DIR / ".env")

EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL", "text-embedding-3-small"
)

CHROMA_DB_PATH = BASE_DIR / os.getenv(
    "CHROMA_DB_PATH", "chroma_db"
)

COLLECTION_NAME = os.getenv(
    "COLLECTION_NAME", "hvac_documents"
)

BATCH_SIZE = 20

EXPECTED_SECTIONS = [
    "Symptoms",
    "Safety first",
    "Tools needed",
    "Step-by-step diagnosis",
    "Common causes & fixes",
    "Typical values / readings",
    "Pro tips from the field",
    "When to escalate",
]


# --------------------------------------------------
# Step 3: Document loading and chunking
# --------------------------------------------------

def load_documents():
    """Load all Markdown documents."""

    documents = []

    if not DOCS_DIR.is_dir():
        raise FileNotFoundError(
            f"Directory not found: {DOCS_DIR}"
        )

    for file_path in sorted(DOCS_DIR.glob("*.md")):
        content = file_path.read_text(
            encoding="utf-8-sig"
        )

        documents.append({
            "source": file_path.name,
            "content": content,
        })

    return documents


def chunk_document(document):
    """Split a Markdown document by section."""

    content = document["content"]
    source = document["source"]

    title_match = re.search(
        r"^# (.+)$", content, re.MULTILINE
    )

    if not title_match:
        raise ValueError(
            f"Missing document title: {source}"
        )

    title = title_match.group(1).strip()

    sections = re.split(
        r"^## (.+)$", content, flags=re.MULTILINE
    )

    section_names = [
        name.strip() for name in sections[1::2]
    ]

    if section_names != EXPECTED_SECTIONS:
        raise ValueError(
            f"Unexpected section structure in {source}: "
            f"{section_names}"
        )

    chunks = []

    for i in range(1, len(sections), 2):
        section_name = sections[i].strip()
        section_content = sections[i + 1].strip()

        if not section_content:
            raise ValueError(
                f"Empty section in {source}: {section_name}"
            )

        chunk_index = len(chunks)

        chunk_id = (
            f"{Path(source).stem}_{chunk_index:02d}"
        )

        chunk_text = (
            f"{title}\n"
            f"{section_name}\n\n"
            f"{section_content}"
        )

        chunks.append({
            "id": chunk_id,
            "text": chunk_text,
            "metadata": {
                "source": source,
                "title": title,
                "section": section_name,
                "chunk_index": chunk_index,
            },
        })

    return chunks


def create_chunks(documents):
    """Combine chunks from all documents."""

    all_chunks = []

    for document in documents:
        all_chunks.extend(chunk_document(document))

    return all_chunks


# --------------------------------------------------
# Step 4: OpenAI embeddings
# --------------------------------------------------

def create_embeddings(chunks):
    """Generate embeddings in batches using OpenAI."""

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key or api_key == "your_api_key_here":
        raise ValueError(
            "OPENAI_API_KEY is missing from .env."
        )

    client = OpenAI(api_key=api_key)

    all_embeddings = []
    total_tokens = 0

    for start in range(0, len(chunks), BATCH_SIZE):
        batch = chunks[start:start + BATCH_SIZE]

        texts = [chunk["text"] for chunk in batch]

        print(
            f"Embedding chunks {start + 1}-"
            f"{start + len(batch)} of {len(chunks)}..."
        )

        response = client.embeddings.create(
            model=EMBEDDING_MODEL,
            input=texts,
            encoding_format="float",
        )

        # Preserve the original input order.
        ordered_data = sorted(
            response.data,
            key=lambda item: item.index,
        )

        batch_embeddings = [
            item.embedding for item in ordered_data
        ]

        if len(batch_embeddings) != len(batch):
            raise ValueError(
                "Embedding response size mismatch."
            )

        all_embeddings.extend(batch_embeddings)

        total_tokens += response.usage.total_tokens

    return all_embeddings, total_tokens


# --------------------------------------------------
# Step 4: ChromaDB persistent storage
# --------------------------------------------------

def get_collection():
    """Create or open the persistent vector collection."""

    db_client = chromadb.PersistentClient(
        path=str(CHROMA_DB_PATH)
    )

    collection = db_client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=None,
        configuration={
            "hnsw": {"space": "cosine"}
        },
        metadata={
            "embedding_model": EMBEDDING_MODEL
        },
    )

    # Prevent mixing embeddings from different models.
    stored_model = (collection.metadata or {}).get(
        "embedding_model"
    )

    if stored_model != EMBEDDING_MODEL:
        raise ValueError(
            "Embedding model mismatch. "
            "Use a new collection or rebuild the index."
        )

    return collection


def store_chunks(collection, chunks, embeddings):
    """Insert or update chunks and their embeddings."""

    if len(chunks) != len(embeddings):
        raise ValueError(
            "Chunk and embedding counts do not match."
        )

    ids = [chunk["id"] for chunk in chunks]

    documents = [
        chunk["text"] for chunk in chunks
    ]

    metadatas = [
        chunk["metadata"] for chunk in chunks
    ]

    # Update existing records or insert new ones.
    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas,
    )

    # Remove records that no longer exist in the source files.
    existing_ids = set(
        collection.get(include=[])["ids"]
    )

    stale_ids = sorted(existing_ids - set(ids))

    if stale_ids:
        collection.delete(ids=stale_ids)
        print(f"Stale records removed: {len(stale_ids)}")

    return collection.count()


# --------------------------------------------------
# Main ingestion pipeline
# --------------------------------------------------

def main():
    """Load, chunk, embed, and store HVAC documents."""

    print("Starting HVAC ingestion pipeline...")

    documents = load_documents()

    if not documents:
        raise ValueError("No Markdown documents found.")

    print(f"Documents loaded: {len(documents)}")

    chunks = create_chunks(documents)

    print(f"Chunks created: {len(chunks)}")

    chunk_ids = [chunk["id"] for chunk in chunks]

    if len(chunk_ids) != len(set(chunk_ids)):
        raise ValueError("Duplicate chunk IDs detected.")

    print("Chunk IDs are unique: True")

    safety_count = sum(
        chunk["metadata"]["section"] == "Safety first"
        for chunk in chunks
    )

    print(f"Safety chunks: {safety_count}")

    # Check the collection before requesting embeddings.
    collection = get_collection()

    print(f"\nEmbedding model: {EMBEDDING_MODEL}")

    embeddings, total_tokens = create_embeddings(chunks)

    dimensions = len(embeddings[0])

    if any(len(vector) != dimensions for vector in embeddings):
        raise ValueError("Inconsistent embedding dimensions.")

    print(f"Embeddings generated: {len(embeddings)}")
    print(f"Embedding dimensions: {dimensions}")
    print(f"Total tokens used: {total_tokens}")

    if EMBEDDING_MODEL == "text-embedding-3-small":
        estimated_cost = total_tokens / 1_000_000 * 0.02
        print(f"Estimated API cost: ${estimated_cost:.6f}")

    print("\nStoring chunks in ChromaDB...")

    stored_count = store_chunks(
        collection, chunks, embeddings
    )

    if stored_count != len(chunks):
        raise ValueError("Stored record count mismatch.")

    print(f"Collection name: {COLLECTION_NAME}")
    print(f"Records stored: {stored_count}")
    print(f"Database path: {CHROMA_DB_PATH}")

    print("\nIngestion completed successfully.")


if __name__ == "__main__":
    main()