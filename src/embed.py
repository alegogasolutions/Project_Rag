from functools import lru_cache

from sentence_transformers import SentenceTransformer

from config import EMBEDDING_MODEL
from src.errors import RAGError
from src.logging_utils import logger


@lru_cache(maxsize=1)
def get_embedding_model():
    """Carga el modelo de embeddings local."""

    logger.info(
        "Cargando modelo de embeddings: %s",
        EMBEDDING_MODEL
    )

    return SentenceTransformer(EMBEDDING_MODEL)


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    """Genera embeddings localmente."""

    if not texts:
        raise RAGError(
            "No se han proporcionado textos para vectorizar."
        )

    if any(
        not isinstance(text, str) or not text.strip()
        for text in texts
    ):
        raise RAGError(
            "Los textos para vectorizar no pueden estar vacíos."
        )

    try:
        model = get_embedding_model()

        embeddings = model.encode(
            texts,
            batch_size=32,
            normalize_embeddings=True,
            show_progress_bar=len(texts) > 32
        ).tolist()

    except Exception as error:
        logger.error(
            "Error generando embeddings: %s",
            type(error).__name__
        )

        raise RAGError(
            "No se han podido generar los embeddings locales."
        ) from error

    if len(embeddings) != len(texts):
        raise RAGError(
            "El número de embeddings no coincide "
            "con los textos enviados."
        )

    logger.info(
        "Embeddings generados correctamente: %s",
        len(embeddings)
    )

    return embeddings