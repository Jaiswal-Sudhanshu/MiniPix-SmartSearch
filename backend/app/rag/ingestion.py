"""
Ingestion pipeline: Document Loader -> Text Cleaning -> Chunking ->
Embedding Generation -> Store Embeddings.

Exposed as both a library function (used by POST /ingest and by
`scripts/ingest_data.py`) so ingestion behaves identically whether it's
triggered via the API or a one-off CLI run during deployment.
"""
import uuid

from sqlalchemy.orm import Session

from app.core.logging_config import logger
from app.models.document import Document as DocumentModel
from app.rag.chunking.text_splitter import chunk_documents
from app.rag.loaders.document_loader import SOURCE_LOADERS
from app.rag.retriever.vector_store import get_vector_store
from app.utils.text_cleaning import compute_checksum


def ingest_all(db: Session) -> dict:
    """
    Run the full ingestion pipeline across every registered data source.
    Idempotent: re-ingesting unchanged sources (same checksum) is skipped,
    so this is safe to call repeatedly (e.g. on every deploy).
    """
    store = get_vector_store()
    details = []
    total_chunks = 0

    for doc_type, loader_fn in SOURCE_LOADERS.items():
        try:
            docs = loader_fn()
        except FileNotFoundError:
            logger.warning(f"Ingestion skipped for '{doc_type}': source file missing")
            continue

        if not docs:
            continue

        source_name = docs[0].metadata["source"]
        combined_text = "\n".join(d.page_content for d in docs)
        checksum = compute_checksum(combined_text)

        existing = (
            db.query(DocumentModel)
            .filter(DocumentModel.source_name == source_name)
            .order_by(DocumentModel.ingested_at.desc())
            .first()
        )
        if existing and existing.checksum == checksum:
            logger.info(f"Skipping unchanged source: {source_name}")
            details.append({"source": source_name, "status": "unchanged", "chunks": existing.chunk_count})
            continue

        chunks = chunk_documents(docs)
        ids = [str(uuid.uuid4()) for _ in chunks]
        store.add_documents(documents=chunks, ids=ids)

        record = DocumentModel(
            source_name=source_name,
            doc_type=doc_type,
            chunk_count=len(chunks),
            checksum=checksum,
        )
        db.add(record)
        db.commit()

        total_chunks += len(chunks)
        details.append({"source": source_name, "status": "ingested", "chunks": len(chunks)})
        logger.info(f"Ingested {len(chunks)} chunks from {source_name}")

    return {
        "documents_processed": len(details),
        "chunks_created": total_chunks,
        "details": details,
    }
