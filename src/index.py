from pathlib import Path
from src.embed import generate_embeddings
from src.errors import RAGError
from src.logging_utils import logger
from config import EMBEDDING_MODEL

import chromadb


PROJECT_DIR = Path(__file__).resolve().parent.parent
CHROMA_DIR = PROJECT_DIR / "chroma"

client = chromadb.PersistentClient(
    path=str(CHROMA_DIR)
)

collection = client.get_or_create_collection(
    name="donana_local"
)


def index_documents(chunks):
    """Reconstruye el índice vectorial del corpus."""

    if not chunks:
        raise RAGError(
            "No hay fragmentos disponibles para indexar."
        )
    texts = [chunk.page_content for chunk in chunks]
    metadatas = [
        {
            **chunk.metadata,
            "embedding_model": EMBEDDING_MODEL
        }
        for chunk in chunks
    ]

    logger.info(
        "Generando embeddings para %s fragmentos.",
        len(chunks)
    )

    logger.info(
        "Modelo de embeddings: %s",
        EMBEDDING_MODEL
    )

    # Generar embeddings antes de modificar el índice.
    embeddings = generate_embeddings(texts)

    ids = [f"chunk_{i}" for i in range(len(chunks))]

    # Eliminar los vectores anteriores.
    previous_ids = collection.get(include=[])["ids"]

    if previous_ids:
        collection.delete(ids=previous_ids)

    logger.info(
        "Fragmentos anteriores eliminados: %s",
        len(previous_ids)
    )

    # Almacenar los nuevos vectores.
    collection.upsert(
        ids=ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas
    )

    total = collection.count()

    if total != len(chunks):
        raise RAGError(
            "El número de fragmentos almacenados "
            "no coincide con el corpus."
        )

    logger.info(
        "Indexación completada | Fragmentos almacenados: %s",
        total
    )

    return total


def get_collection_count():
    """Devuelve el número de fragmentos almacenados."""
    return collection.count()