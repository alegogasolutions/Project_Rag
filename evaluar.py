import json
from pathlib import Path
from time import perf_counter

from src.retrieve import retrieve_documents
from src.generate import answer_question, FALLBACK_RESPONSE

BASE_DIR = Path(__file__).resolve().parent
QUESTIONS_FILE = BASE_DIR / "queries" / "preguntas_evaluacion.json"
OUTPUT_FILE = BASE_DIR / "entregables" / "resultados_evaluacion.json"

K_VALUES = [2, 5]


def load_questions():
    with QUESTIONS_FILE.open("r", encoding="utf-8-sig") as file:
        return json.load(file)


def evaluate_retrieval(question, k):
    start = perf_counter()

    results = retrieve_documents(question["pregunta"], k=k)

    elapsed = perf_counter() - start

    documents = (results.get("documents") or [[]])[0]
    metadatas = (results.get("metadatas") or [[]])[0]
    distances = (results.get("distances") or [[]])[0]

    fragments = []
    matching_ranks = []

    for i, document in enumerate(documents):
        metadata = metadatas[i]

        matches = (
            question["tipo"] == "recuperacion"
            and metadata.get("source") == question["fuente_esperada"]
            and metadata.get("page") == question["pagina_esperada"]
        )

        if matches:
            matching_ranks.append(i + 1)

        fragments.append({
            "posicion": i + 1,
            "fuente": metadata.get("source"),
            "pagina": metadata.get("page"),
            "distancia": distances[i] if i < len(distances) else None,
            "coincidencia_pagina": matches,
            "contenido": document
        })

    is_retrieval = question["tipo"] == "recuperacion"

    return {
        "k": k,
        "tiempo_segundos": round(elapsed, 4),
        "fragmentos_recuperados": len(documents),
        "hit_pagina": int(bool(matching_ranks)) if is_retrieval else None,
        "reciprocal_rank_pagina": (
            1 / matching_ranks[0] if matching_ranks else 0
        ) if is_retrieval else None,
        "fragmentos": fragments
    }


def evaluate_generation(question, k):
    start = perf_counter()

    result = answer_question(question["pregunta"], k=k)

    elapsed = perf_counter() - start
    answer = result["answer"]

    abstention = answer.strip() == FALLBACK_RESPONSE.strip()

    return {
        "k": k,
        "respuesta": answer,
        "esperado": question["esperado"],
        "tiempo_segundos": round(elapsed, 4),
        "abstencion": abstention,
        "abstencion_correcta": (
            abstention if question["tipo"] == "abstencion" else None
        ),
        "fuentes": result["sources"],
        "contexto": result["context"],
        "exactitud_manual": None,
        "fundamentacion_manual": None
    }


def save_results(results):
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(results, file, ensure_ascii=False, indent=4)


def main():
    questions = load_questions()
    all_results = []

    print(f"Preguntas de evaluacion: {len(questions)}")
    print(f"Valores de K: {K_VALUES}")

    for question in questions:
        print("\n" + "=" * 70)
        print(f"Pregunta {question['id']}: {question['pregunta']}")

        record = {
            "id": question["id"],
            "pregunta": question["pregunta"],
            "tipo": question["tipo"],
            "esperado": question["esperado"],
            "fuente_esperada": question["fuente_esperada"],
            "pagina_esperada": question["pagina_esperada"],
            "recuperacion": [],
            "generacion": []
        }

        for k in K_VALUES:
            print(f"\nEvaluando K={k}")

            try:
                retrieval = evaluate_retrieval(question, k)
                record["recuperacion"].append(retrieval)

                print(
                    "Fragmentos recuperados:",
                    retrieval["fragmentos_recuperados"]
                )
                print("Hit de pagina:", retrieval["hit_pagina"])
                print("Tiempo:", retrieval["tiempo_segundos"], "s")

            except Exception as error:
                record["recuperacion"].append({
                    "k": k,
                    "error": str(error)
                })
                print("Error de recuperacion:", error)

            try:
                generation = evaluate_generation(question, k)
                record["generacion"].append(generation)

                print("Respuesta:", generation["respuesta"])

            except Exception as error:
                record["generacion"].append({
                    "k": k,
                    "error": str(error)
                })
                print("Error de generacion:", error)

        all_results.append(record)
        save_results(all_results)

    print("\nEvaluacion finalizada.")
    print("Resultados guardados en:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
