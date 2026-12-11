import argparse
from time import perf_counter

from src.load import load_corpus
from src.chunk import split_documents
from src.index import index_documents, get_collection_count
from src.retrieve import retrieve_documents
from src.generate import responder
from config import TOP_K, MAX_CHUNKS
from src.errors import RAGError

def index_corpus():
    """Carga, divide e indexa todos los documentos del corpus."""

    documents = load_corpus()

    pdf_documents = [
        doc for doc in documents
        if doc.metadata.get("format") == "pdf"
    ]

    csv_documents = [
        doc for doc in documents
        if doc.metadata.get("format") == "csv"
    ]

    print("Archivos diferentes:", len({
        doc.metadata["source"] for doc in documents
    }))
    print("Documentos PDF:", len(pdf_documents))
    print("Documentos CSV:", len(csv_documents))
    print("Total de documentos:", len(documents))

    chunks = split_documents(documents)

    print("Fragmentos generados:", len(chunks))

    total_indexed = index_documents(chunks)

    print("Fragmentos indexados:", total_indexed)
    print("Fragmentos almacenados:", get_collection_count())


def query_question(question, k=TOP_K):
    """Recupera fragmentos sin generar una respuesta con el LLM."""

    question = question.strip()

    if not question:
        raise ValueError("La pregunta no puede estar vacía.")

    if k < 1:
        raise ValueError("El valor de K debe ser mayor que cero.")

    total_chunks = get_collection_count()

    if total_chunks == 0:
        raise ValueError(
            "El índice está vacío. Ejecuta primero --index."
        )

    effective_k = min(k, total_chunks)

    start = perf_counter()

    results = retrieve_documents(question, k=effective_k)

    elapsed = perf_counter() - start

    documents = results.get("documents") or [[]]
    metadatas = results.get("metadatas") or [[]]
    distances = results.get("distances") or [[]]

    chunks = documents[0]
    metadata_list = metadatas[0]
    distance_list = distances[0]

    print("\nPREGUNTA:")
    print(question)

    print("\nMÉTRICAS DE RECUPERACIÓN:")
    print("K solicitado:", k)
    print("K efectivo:", effective_k)
    print("Fragmentos recuperados:", len(chunks))
    print(f"Tiempo de recuperación: {elapsed:.4f} segundos")

    if not chunks:
        print("\nNo se han recuperado fragmentos.")
        return

    print("\nCONTEXTO RECUPERADO:")

    for i, chunk in enumerate(chunks):
        metadata = (
            metadata_list[i] or {}
            if i < len(metadata_list)
            else {}
        )

        print("\n" + "=" * 60)
        print(f"FRAGMENTO {i + 1}")
        print("Fuente:", metadata.get("source", "Desconocida"))

        if "page" in metadata:
            print("Página (metadato):", metadata["page"])
        if "id" in metadata:
            print("ID del registro:", metadata["id"])
        if "source_original" in metadata:
            print("Fuente original:", metadata["source_original"])
        if i < len(distance_list):
            print(f"Distancia: {distance_list[i]:.4f}")

        print("\nContenido:")
        print(chunk)


def ask_question(question):
    """Consulta el sistema RAG sin volver a indexar."""

    question = question.strip()

    if not question:
        raise ValueError("La pregunta no puede estar vacía.")

    result = responder(question)

    if result.get("error"):
        raise RAGError(result["error"])

    print("\nPREGUNTA:")
    print(result["pregunta"])

    print("\nRESPUESTA:")
    print(result["respuesta"])

    print("\nFUENTES:")

    for source in result["fuentes"]:
        print(source)


def main():
    parser = argparse.ArgumentParser(
        description="Sistema RAG sobre el Parque Nacional de Doñana"
    )

    actions = parser.add_mutually_exclusive_group(required=True)

    actions.add_argument(
        "--index",
        action="store_true",
        help="Indexar el corpus documental"
    )

    actions.add_argument(
        "--query",
        type=str,
        help="Recuperar fragmentos sin generar una respuesta"
    )

    actions.add_argument(
        "--ask",
        type=str,
        help="Realizar una pregunta al sistema RAG"
    )

    parser.add_argument(
        "--k",
        type=int,
        default=None,
        help=f"Número de fragmentos para --query (por defecto: {TOP_K})"
    )

    args = parser.parse_args()

    if args.k is not None and args.query is None:
        parser.error("--k solo puede utilizarse con --query.")

    if args.k is not None and args.k < 1:
        parser.error("--k debe ser mayor que cero.")

    print("Máximo de fragmentos configurado:", MAX_CHUNKS)
    print("TOP_K configurado:", TOP_K)

    try:
        if args.index:
            index_corpus()

        elif args.query is not None:
            query_question(
                args.query,
                k=args.k if args.k is not None else TOP_K
            )

        elif args.ask is not None:
            ask_question(args.ask)

    except (ValueError, RAGError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()
