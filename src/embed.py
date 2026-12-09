from google.genai.errors import APIError

from src.gemini_client import get_gemini_client
from src.errors import RAGError, format_api_error
from src.logging_utils import logger


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    """Convierte textos en vectores numéricos por lotes usando Gemini."""

    if not texts:
        raise RAGError("No se han proporcionado textos para vectorizar.")

    if any(not isinstance(text, str) or not text.strip() for text in texts):
        raise RAGError("Los textos para vectorizar no pueden estar vacíos.")

    embeddings = []
    batch_size = 50

    try:
        client = get_gemini_client()
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]

            response = client.models.embed_content(
                model="gemini-embedding-001",
                contents=batch
            )

            if not response.embeddings:
                raise RAGError("Gemini no ha devuelto embeddings.")

            embeddings.extend(
                embedding.values
                for embedding in response.embeddings
            )

    except APIError as error:
        message = format_api_error(error)

        logger.error(
            "Error de embeddings. Código: %s. %s",
            error.code,
            message
        )

        raise RAGError(message) from error

    if len(embeddings) != len(texts):
        raise RAGError(
            "El número de embeddings no coincide con los textos enviados."
        )

    return embeddings
