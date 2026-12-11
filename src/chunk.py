from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from config import CHUNK_SIZE, CHUNK_OVERLAP, MAX_CHUNKS
from src.logging_utils import logger


def split_documents(documents: list[Document]) -> list[Document]:
    """Divide los documentos en fragmentos y limita su cantidad."""

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len,
        separators=["\n\n", "\n", " ", ""]
    )

    chunks = text_splitter.split_documents(documents)

    logger.info("Fragmentos generados: %s", len(chunks))

    if len(chunks) > MAX_CHUNKS:
        logger.warning(
            "Se supera MAX_CHUNKS: se conservarán %s de %s fragmentos.",
            MAX_CHUNKS,
            len(chunks)
        )
        chunks = chunks[:MAX_CHUNKS]

    return chunks