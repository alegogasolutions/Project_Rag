import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "entregables" / "resultados_evaluacion.json"
OUTPUT_FILE = BASE_DIR / "entregables" / "revision_manual.txt"


def main():
    with INPUT_FILE.open("r", encoding="utf-8") as file:
        results = json.load(file)

    lines = []

    for record in results:
        lines.append("=" * 80)
        lines.append(f"PREGUNTA {record['id']}")
        lines.append(record["pregunta"])
        lines.append(f"Tipo: {record['tipo']}")
        lines.append(f"Respuesta esperada: {record['esperado']}")
        lines.append(f"Fuente esperada: {record['fuente_esperada']}")
        lines.append(f"Pagina esperada: {record['pagina_esperada']}")

        for retrieval in record["recuperacion"]:
            k = retrieval["k"]

            lines.append(f"\n--- RECUPERACION K={k} ---")

            if "error" in retrieval:
                lines.append(retrieval["error"])
                continue

            for fragment in retrieval["fragmentos"]:
                lines.append(
                    f"\nFragmento {fragment['posicion']}"
                )
                lines.append(f"Fuente: {fragment['fuente']}")
                lines.append(f"Pagina: {fragment['pagina']}")
                lines.append(fragment["contenido"])

        for generation in record["generacion"]:
            lines.append(
                f"\n--- GENERACION K={generation['k']} ---"
            )

            if "error" in generation:
                lines.append(generation["error"])
                continue

            lines.append(generation["respuesta"])
            lines.append("\nContexto utilizado:")

            for fragment in generation["contexto"]:
                lines.append(fragment)

        lines.append("\n")

    OUTPUT_FILE.write_text(
        "\n".join(lines),
        encoding="utf-8"
    )

    print("Preguntas exportadas:", len(results))
    print("Archivo generado:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
