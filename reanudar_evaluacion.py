import json
from time import sleep

from evaluar import (
    OUTPUT_FILE,
    load_questions,
    evaluate_generation,
    save_results
)


def main():
    with OUTPUT_FILE.open("r", encoding="utf-8") as file:
        results = json.load(file)

    questions = {
        question["id"]: question
        for question in load_questions()
    }

    pending = [
        (record, i, generation["k"])
        for record in results
        for i, generation in enumerate(record["generacion"])
        if "error" in generation
    ]

    print("Generaciones pendientes:", len(pending))

    completed = 0

    for record, position, k in pending:
        question = questions[record["id"]]

        print("\nPregunta:", question["id"])
        print(question["pregunta"])
        print("K:", k)

        try:
            generation = evaluate_generation(question, k)

            record["generacion"][position] = generation

            save_results(results)

            completed += 1

            print("Respuesta:", generation["respuesta"])
            print("Resultado guardado correctamente.")

        except Exception as error:
            print("Error:", error)
            print("Evaluacion interrumpida para evitar mas solicitudes.")
            break

        if completed < len(pending):
            print("Esperando 15 segundos...")
            sleep(15)

    print("\nGeneraciones recuperadas:", completed)
    print("Generaciones pendientes:", len(pending) - completed)


if __name__ == "__main__":
    main()
