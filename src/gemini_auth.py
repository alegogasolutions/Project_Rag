import os
from dotenv import load_dotenv
from src.errors import RAGError


def get_gemini_api_key() -> str:
    """Carga y valida la clave API de Gemini."""

    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY", "").strip()

    if not api_key:
        raise RAGError(
            "No se ha configurado GEMINI_API_KEY. "
            "Comprueba el archivo .env."
        )

    return api_key