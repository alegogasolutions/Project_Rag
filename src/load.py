from pathlib import Path
from pypdf import PdfReader
from langchain_core.documents import Document
from src.logging_utils import logger

import pandas as pd
import re


PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"


def clean_text(text: str) -> str:
    """Limpia espacios y saltos de línea."""
    text = re.sub(r"\s+", " ", text or "")
    return text.strip()


def load_pdf(file_path: Path) -> list[Document]:
    """Carga las páginas con contenido textual de un PDF."""

    reader = PdfReader(str(file_path))
    documents = []

    for page_number, page in enumerate(reader.pages, start=1):
        cleaned_text = clean_text(page.extract_text())

        if not cleaned_text:
            logger.warning(
                "Página vacía omitida: %s | Página: %s",
                file_path.name,
                page_number
            )
            continue

        documents.append(
            Document(
                page_content=cleaned_text,
                metadata={
                    "page": page_number,
                    "source": file_path.name,
                    "format": "pdf",
                },
            )
        )

    logger.info(
        "PDF cargado: %s | Páginas con texto: %s",
        file_path.name,
        len(documents)
    )

    return documents


def load_csv(file_path: Path) -> list[Document]:
    """Carga preguntas frecuentes y conserva su fuente original."""

    dataframe = pd.read_csv(
        file_path,
        encoding="utf-8-sig",
        keep_default_na=False
    )

    required_columns = {"id", "pregunta", "respuesta", "fuente"}

    if not required_columns.issubset(dataframe.columns):
        raise ValueError(
            f"El CSV {file_path.name} no contiene todas "
            "las columnas obligatorias."
        )

    documents = []

    for _, row in dataframe.iterrows():
        question = clean_text(str(row["pregunta"]))
        answer = clean_text(str(row["respuesta"]))
        source = clean_text(str(row["fuente"]))

        if not question or not answer or not source:
            logger.warning(
                "Fila incompleta omitida: %s | ID: %s",
                file_path.name,
                row["id"]
            )
            continue

        content = (
            f"Pregunta: {question}\n"
            f"Respuesta: {answer}"
        )

        documents.append(
            Document(
                page_content=content,
                metadata={
                    "source": file_path.name,
                    "format": "csv",
                    "id": int(row["id"]),
                    "question": question,
                    "source_original": source,
                },
            )
        )

    logger.info(
        "CSV cargado: %s | Registros: %s",
        file_path.name,
        len(documents)
    )

    return documents


def load_corpus(data_dir: Path = DATA_DIR) -> list[Document]:
    """Carga automáticamente todos los PDF y CSV del corpus."""

    if not data_dir.is_dir():
        raise ValueError(
            f"No existe la carpeta de datos: {data_dir}"
        )

    documents = []

    for file_path in sorted(data_dir.iterdir()):
        if not file_path.is_file():
            continue

        extension = file_path.suffix.lower()

        if extension == ".pdf":
            documents.extend(load_pdf(file_path))

        elif extension == ".csv":
            documents.extend(load_csv(file_path))

    if not documents:
        raise ValueError(
            "No se han encontrado documentos válidos en el corpus."
        )

    logger.info(
        "Corpus cargado correctamente | Documentos: %s",
        len(documents)
    )

    return documents