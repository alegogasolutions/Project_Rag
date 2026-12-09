from src.embed import generate_embeddings
from src.index import collection
from src.errors import RAGError, validate_question
from src.logging_utils import logger
from config import TOP_K


def retrieve_documents(question: str, k: int = TOP_K):
    """Recupera los fragmentos más relevantes para una pregunta."""

    question = validate_question(question)

    if not isinstance(k, int) or isinstance(k, bool) or k < 1:
        raise RAGError("El valor de K debe ser un entero positivo.")

    total_chunks = collection.count()

    if total_chunks == 0:
        raise RAGError(
            "El índice está vacío. Ejecuta primero --index."
        )

    effective_k = min(k, total_chunks)

    logger.info(
        "Recuperación iniciada. Pregunta: %s | K solicitado: %s | K efectivo: %s",
        question,
        k,
        effective_k
    )

    question_embeddings = generate_embeddings([question])[0]

    results = collection.query(
        query_embeddings=[question_embeddings],
        n_results=effective_k
    )

    documents = results.get("documents") or [[]]

    logger.info(
        "Fragmentos recuperados: %s",
        len(documents[0])
    )

    return results
