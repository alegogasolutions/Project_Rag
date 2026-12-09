from google.genai.errors import APIError


class RAGError(Exception):
    """Error controlado del sistema RAG."""


def validate_question(question: str) -> str:
    """Valida y normaliza una pregunta antes de consultar la API."""

    if not isinstance(question, str):
        raise RAGError("La pregunta debe ser un texto.")

    question = question.strip()

    if not question:
        raise RAGError("La pregunta no puede estar vacía.")

    return question


def format_api_error(error: APIError) -> str:
    """Convierte errores de Gemini en mensajes comprensibles."""

    code = getattr(error, "code", None)

    if code in (401, 403):
        return (
            "Error de autenticación o permisos de Gemini. "
            "Comprueba la clave API y su configuración."
        )

    if code == 429:
        return (
            "Se ha alcanzado el límite de cuota de Gemini. "
            "Espera unos minutos o revisa tu cuota disponible."
        )

    if code in (500, 502, 503, 504):
        return (
            "El servicio de Gemini no está disponible temporalmente. "
            "Inténtalo de nuevo más tarde."
        )

    if code == 400:
        return "Gemini ha rechazado la solicitud enviada."

    if code == 404:
        return "El modelo o recurso solicitado no está disponible."

    return "Se ha producido un error al consultar la API de Gemini."
