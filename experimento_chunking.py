from statistics import mean

from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.load import load_corpus
from src.embed import get_embedding_model
from config import MAX_CHUNKS


CONFIGURACIONES = [
    (800, 150),
    (500, 100),
    (350, 70)
]


def main():
    documents = load_corpus()
    model = get_embedding_model()

    print("\nDocumentos originales:", len(documents))
    print("Limite de fragmentos:", MAX_CHUNKS)
    print("Longitud maxima del modelo:", model.max_seq_length, "tokens")

    for chunk_size, chunk_overlap in CONFIGURACIONES:

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )

        chunks = splitter.split_documents(documents)

        lengths = [
            len(chunk.page_content)
            for chunk in chunks
        ]

        token_lengths = [
            len(model.tokenizer.encode(
                chunk.page_content,
                truncation=False
            ))
            for chunk in chunks
        ]

        exceeding = sum(
            length > model.max_seq_length
            for length in token_lengths
        )

        print("\n" + "=" * 60)
        print("CHUNK_SIZE:", chunk_size)
        print("CHUNK_OVERLAP:", chunk_overlap)
        print("Fragmentos generados:", len(chunks))
        print("Fragmentos conservados:", min(len(chunks), MAX_CHUNKS))
        print("Longitud media:", round(mean(lengths), 2))
        print("Longitud minima:", min(lengths))
        print("Longitud maxima:", max(lengths))
        print("Media de tokens:", round(mean(token_lengths), 2))
        print("Fragmentos que superan el limite de tokens:", exceeding)
        print("Porcentaje:", round(exceeding / len(chunks) * 100, 2), "%")


if __name__ == "__main__":
    main()
