# Project_Rag – Chatbot RAG sobre Doñana

## 1. Descripción

Sistema RAG (Retrieval-Augmented Generation) especializado en el espacio natural de Doñana.

Permite realizar consultas sobre biodiversidad, conservación, turismo, tradiciones y desarrollo sostenible utilizando un corpus documental de fuentes institucionales.

El sistema combina embeddings locales, recuperación vectorial mediante ChromaDB y generación de respuestas mediante Gemini.

## 2. Funcionalidades

- Carga de documentos PDF y CSV.
- Fragmentación configurable.
- Generación local de embeddings.
- Indexación vectorial persistente.
- Recuperación documental independiente mediante CLI.
- Generación de respuestas fundamentadas.
- Abstención ante ausencia de evidencia.
- Validación de entradas.
- Gestión de errores de API.
- Interfaz Streamlit con fuentes y métricas.
- Evaluación comparativa de recuperación y generación.
- Pruebas automatizadas.

## 3. Tecnologías

- Python
- LangChain
- ChromaDB
- Sentence Transformers
- Gemini API
- Streamlit
- Pandas
- PyPDF
- Python-dotenv
- Unittest

### Modelos utilizados

Embeddings:

sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2

Generación:

gemini-3.5-flash-lite

Los embeddings se generan localmente. Gemini se utiliza exclusivamente para la generación de respuestas.

## 4. Arquitectura

```text
PDF + CSV
    |
    v
Carga y limpieza
    |
    v
Fragmentación
    |
    v
Embeddings locales
    |
    v
ChromaDB persistente
    |
    v
Recuperación TOP_K
    |
    v
Contexto documental
    |
    v
Gemini
    |
    v
Respuesta + fuentes + métricas
```

## 5. Estructura principal

```text
Project_Rag/
|
├── data/
│   ├── informacion_general_donana.pdf
│   ├── biodiversidad_donana.pdf
│   ├── marisma_donana.pdf
│   ├── desarrollo_sostenible_donana_2023.pdf
│   ├── faq_donana.csv
│   └── fuentes.md
|
├── src/
│   ├── load.py
│   ├── chunk.py
│   ├── embed.py
│   ├── index.py
│   ├── retrieve.py
│   ├── generate.py
│   ├── errors.py
│   ├── logging_utils.py
│   ├── gemini_auth.py
│   └── gemini_client.py
|
├── queries/
│   └── preguntas_evaluacion.json
|
├── tests/
│   └── test_robustez.py
|
├── entregables/
│   ├── informe_decisiones.md
│   ├── resultados_evaluacion.json
│   ├── resultados_evaluacion_inicial.json
│   ├── resultados_chunking_800_150.json
│   └── resultados_chunking_500_100.json
|
├── evaluar.py
├── reanudar_evaluacion.py
├── experimento_chunking.py
├── revision_manual.py
├── config.py
├── main.py
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

Los documentos PDF descargables deben colocarse en data/ siguiendo las instrucciones de fuentes.md.

El índice vectorial se genera localmente y no necesita distribuirse con el repositorio.

## 6. Instalación

Clonar el repositorio:

```bash
git clone https://github.com/alegogasolutions/Project_Rag.git
cd Project_Rag
```

Crear un entorno virtual:

```bash
python -m venv .venv
```

Activar el entorno en Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Activar el entorno en Linux o macOS:

```bash
source .venv/bin/activate
```

Instalar las dependencias:

```bash
python -m pip install -r requirements.txt
```

La primera ejecución del modelo de embeddings puede requerir conexión a Internet para descargar sus pesos.

## 7. Configuración de Gemini

Crear un archivo .env en la raíz del proyecto.

En Windows:

```powershell
Copy-Item .env.example .env
```

Configurar la clave:

```env
GEMINI_API_KEY=TU_API_KEY
```

La clave API es privada y no debe subirse al repositorio.

La indexación y la recuperación vectorial no necesitan realizar solicitudes a Gemini.

## 8. Corpus documental

El corpus está compuesto por cuatro documentos PDF y un archivo CSV.

| Archivo | Temática |
|---|---|
| informacion_general_donana.pdf | Información general y turística |
| biodiversidad_donana.pdf | Biodiversidad y conservación |
| marisma_donana.pdf | Marismas y conocimientos tradicionales |
| desarrollo_sostenible_donana_2023.pdf | Desarrollo sostenible |
| faq_donana.csv | Preguntas frecuentes institucionales |

El corpus contiene 95 páginas PDF y 12 registros CSV.

Las FAQ utilizan fuentes institucionales como MITECO, UNESCO y Ramsar.

Consultar [fuentes documentales e instrucciones de descarga](data/fuentes.md) antes de ejecutar la indexación.

Algunos documentos contienen información histórica que no debe interpretarse automáticamente como información actualizada.

## 9. Uso desde la terminal

### Consultar las opciones disponibles

```bash
python main.py --help
```

### Indexar los documentos

```bash
python main.py --index
```

El sistema carga los documentos, genera los fragmentos y sus embeddings y los almacena en ChromaDB.

Con el corpus y la configuración definitivos se generan 464 fragmentos.

### Recuperación vectorial

```bash
python main.py --query "¿Qué animales habitan en Doñana?"
```

Este comando recupera los fragmentos más relevantes sin generar una respuesta mediante Gemini.

### Recuperación con K personalizado

```bash
python main.py --query "¿Qué animales habitan en Doñana?" --k 5
```

### Generación de respuestas

```bash
python main.py --ask "¿Qué factores dificultan la conservación de la tortuga mora en Doñana?"
```

### Generación con K personalizado

```bash
python main.py --ask "¿Qué distancia tiene el carril cicloturista El Arrayán y qué lugares conecta?" --k 5
```

### Comprobar la abstención

```bash
python main.py --ask "¿Cuál es la capital de Japón?"
```

Respuesta esperada:

No dispongo de información suficiente en el corpus para responder a esta pregunta.

### Comprobar la validación

```bash
python main.py --ask "   "
```

El sistema debe rechazar la entrada vacía sin consultar el modelo generativo.

## 10. Interfaz Streamlit

Ejecutar:

```bash
streamlit run app.py
```

La interfaz permite realizar preguntas mediante un chat interactivo.

También muestra las fuentes, los fragmentos recuperados y una tabla de métricas:

- TOP_K solicitado.
- Fragmentos recuperados.
- Tiempo de respuesta.
- Modelo generativo.
- Estado técnico de la consulta.

La barra lateral muestra la configuración y el número de fragmentos almacenados.

## 11. Configuración

Los parámetros principales se encuentran en config.py:

```python
CHUNK_SIZE = 800
CHUNK_OVERLAP = 150
TOP_K = 5
MAX_CHUNKS = 1000

EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
```

CHUNK_SIZE y CHUNK_OVERLAP se expresan en caracteres.

Si se modifica el modelo de embeddings, el corpus o los parámetros de fragmentación, es necesario reconstruir el índice:

```bash
python main.py --index
```

## 12. Evaluación

El conjunto de evaluación contiene 12 preguntas independientes de las FAQ:

- 10 preguntas respondibles mediante el corpus.
- 2 preguntas fuera del corpus.

Se comparan K=2 y K=5.

```bash
python evaluar.py
```

La evaluación realiza 24 generaciones mediante Gemini y almacena los resultados en entregables/resultados_evaluacion.json.

Antes de repetirla, se recomienda conservar una copia de los resultados existentes.

Si aparecen errores de cuota, las generaciones pendientes pueden recuperarse mediante:

```bash
python reanudar_evaluacion.py
```

### Resultados con la fragmentación seleccionada

| Métrica | K=2 | K=5 |
|---|---:|---:|
| Hit@K de página | 70 % | 90 % |
| MRR de página | 0,5500 | 0,6083 |
| Preguntas respondibles contestadas | 5/10 | 8/10 |
| Abstenciones no deseadas | 5 | 2 |
| Abstenciones esperadas | 2/2 | 2/2 |

Las métricas de página no equivalen a precisión semántica y las preguntas contestadas no equivalen necesariamente a respuestas correctas.

## 13. Experimento de chunking

Ejecutar:

```bash
python experimento_chunking.py
```

Se comparan las configuraciones:

| Configuración | Tamaño | Solapamiento | Fragmentos |
|---|---:|---:|---:|
| A | 800 | 150 | 464 |
| B | 500 | 100 | 723 |

La configuración A con K=5 obtuvo mejores resultados funcionales en el conjunto de evaluación.

## 14. Pruebas automatizadas

Ejecutar:

```bash
python -m unittest discover -s tests -v
```

Las pruebas comprueban la validación de preguntas, ausencia de clave API, errores de cuota, errores temporales, fallos de embeddings y visualización de errores y métricas en Streamlit.

Resultado de la última ejecución: 6 pruebas superadas.

## 15. Integración con otros sistemas

El proyecto proporciona una función reutilizable desde otros módulos:

```python
from src.generate import responder

resultado = responder(
    "¿Qué animales habitan en Doñana?"
)

print(resultado["respuesta"])
print(resultado["fuentes"])
print(resultado["metricas"])
```

La función devuelve la respuesta, el contexto, las fuentes, las métricas y los posibles errores.

Esta interfaz facilita la integración posterior con sistemas de agentes y flujos de trabajo más complejos.

## 16. Limitaciones

- Posible truncamiento de fragmentos superiores a 128 tokens.
- Recuperación de fragmentos redundantes o poco relevantes.
- Abstenciones no deseadas en determinadas preguntas.
- Dependencia de la disponibilidad y cuota de Gemini.
- Evaluación semántica manual todavía no exhaustiva.
- Dependencia de la cobertura y antigüedad del corpus.

Como futuras mejoras se plantean la fragmentación basada en tokens, búsqueda híbrida, reranking y evaluación semántica estructurada.

## 17. Documentación

- [Informe de decisiones técnicas](entregables/informe_decisiones.md)
- [Fuentes documentales](data/fuentes.md)
- [Preguntas de evaluación](queries/preguntas_evaluacion.json)

## 18. Autoría

Alejandro García

Proyecto académico: Project Break 1 – RAG Engineering.
