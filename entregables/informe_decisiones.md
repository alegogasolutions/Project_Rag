# Informe de decisiones técnicas – Project RAG Doñana

## 1. Objetivo del proyecto

El objetivo es desarrollar un sistema RAG especializado en Doñana, capaz de recuperar información documental y generar respuestas fundamentadas, evitando inventar información cuando no existe evidencia suficiente.

El proyecto se ha mejorado tras una primera revisión académica, incorporando requisitos funcionales, robustez, métricas y una evaluación más representativa.

## 2. Corpus documental

El corpus está compuesto por cuatro documentos PDF y un archivo CSV:

| Archivo | Contenido |
|---|---|
| informacion_general_donana.pdf | Información general y turística |
| biodiversidad_donana.pdf | Biodiversidad y conservación |
| marisma_donana.pdf | Marismas y conocimientos tradicionales |
| desarrollo_sostenible_donana_2023.pdf | Desarrollo territorial sostenible |
| faq_donana.csv | Preguntas frecuentes de fuentes institucionales |

El corpus contiene 95 páginas PDF y 12 registros CSV, lo que supone un total de 107 documentos antes de la fragmentación.

Las FAQ se han elaborado utilizando fuentes institucionales diferentes del PDF original, incluyendo MITECO, UNESCO y Ramsar.

Las preguntas de evaluación se han redactado de manera independiente de las FAQ y abarcan diferentes documentos y temáticas.

Las referencias y las instrucciones de descarga se encuentran en data/fuentes.md.

## 3. Arquitectura del sistema

El sistema se divide en dos procesos principales.

### Proceso de indexación

1. Carga de documentos PDF y CSV.
2. Limpieza del contenido.
3. Fragmentación de los documentos.
4. Generación local de embeddings.
5. Almacenamiento persistente en ChromaDB.

### Proceso de consulta

1. Validación de la pregunta.
2. Generación del embedding de la consulta.
3. Recuperación de los fragmentos más relevantes.
4. Construcción del contexto.
5. Generación de la respuesta mediante Gemini.
6. Presentación de la respuesta, fuentes y métricas.

La separación entre recuperación y generación permite realizar consultas vectoriales sin utilizar el modelo generativo.

## 4. Elección del modelo de embeddings

Inicialmente se utilizaban embeddings mediante la API de Gemini.

Durante la ampliación del corpus se produjeron errores de cuota HTTP 429 que impedían completar la indexación.

Para resolver este problema se decidió utilizar el modelo local:

sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2

Este modelo genera vectores de 384 dimensiones y permite realizar la indexación y la recuperación sin consumir cuota de Gemini.

Gemini se mantiene como modelo generativo mediante gemini-3.5-flash-lite.

El cambio permite separar las limitaciones de disponibilidad de la API generativa del proceso de recuperación documental.

## 5. Evaluación del sistema

Se ha diseñado un conjunto de 12 preguntas:

- 10 preguntas cuya respuesta está disponible en el corpus.
- 2 preguntas cuya respuesta no está disponible en el corpus.

Se han utilizado las mismas preguntas para comparar dos valores de TOP_K y dos configuraciones de fragmentación.

### Métricas utilizadas

- Hit@K de página: proporción de preguntas en las que se recupera la página documental esperada.
- MRR de página: media del inverso de la posición de la primera coincidencia documental.
- Preguntas respondibles contestadas: consultas dentro del corpus que reciben una respuesta distinta de la abstención.
- Abstenciones esperadas: consultas fuera del corpus en las que el sistema evita responder sin evidencia.
- Abstenciones no deseadas: consultas respondibles en las que el sistema no encuentra evidencia suficiente.
- Tiempo de recuperación y generación.
- Revisión cualitativa de respuestas y fragmentos.

Hit@K y MRR se calculan sobre las diez preguntas respondibles.

La coincidencia de página no garantiza la relevancia exacta de un fragmento. Asimismo, generar una respuesta no implica necesariamente que sea correcta.

## 6. Experimento de recuperación: elección de TOP_K

Con la configuración de fragmentación de 800 caracteres y 150 de solapamiento se obtuvieron los siguientes resultados:

| Métrica | K=2 | K=5 |
|---|---:|---:|
| Preguntas evaluadas | 12 | 12 |
| Hit@K de página | 70 % | 90 % |
| MRR de página | 0,5500 | 0,6083 |
| Preguntas respondibles contestadas | 5/10 | 8/10 |
| Abstenciones no deseadas | 5 | 2 |
| Abstenciones esperadas | 2/2 | 2/2 |

El aumento de K permite recuperar más evidencia documental.

El Hit@K mejora 20 puntos porcentuales y las abstenciones no deseadas se reducen un 60 %.

La configuración K=5 mantiene las abstenciones correctas en las preguntas fuera del corpus.

### Decisión

Se establece TOP_K=5 como valor predeterminado.

Esta configuración ofrece mejores resultados en el conjunto de evaluación utilizado, aunque puede incorporar fragmentos redundantes o poco relevantes.

## 7. Experimento de fragmentación

Se han comparado dos configuraciones sobre el mismo corpus documental.

| Métrica | Configuración A | Configuración B |
|---|---:|---:|
| CHUNK_SIZE | 800 | 500 |
| CHUNK_OVERLAP | 150 | 100 |
| Fragmentos generados | 464 | 723 |
| Longitud media en caracteres | 708,58 | 464,32 |
| Longitud media en tokens | 176,29 | 116,40 |
| Fragmentos superiores a 128 tokens | 395 | 232 |
| Porcentaje superior al límite | 85,13 % | 32,09 % |

El modelo de embeddings admite una longitud máxima de 128 tokens.

Los fragmentos que superan este límite pueden perder parte de su información durante la vectorización.

La configuración B reduce considerablemente el riesgo de truncamiento, aunque aumenta el número de fragmentos almacenados.

### Comparación funcional

Se reconstruyó el índice y se ejecutaron las mismas 12 preguntas con ambas configuraciones y ambos valores de K.

| Métrica | A K=2 | A K=5 | B K=2 | B K=5 |
|---|---:|---:|---:|---:|
| Hit@K de página | 70 % | 90 % | 60 % | 90 % |
| Preguntas respondibles contestadas | 5/10 | 8/10 | 3/10 | 5/10 |
| Abstenciones no deseadas | 5 | 2 | 7 | 5 |
| Abstenciones esperadas | 2/2 | 2/2 | 2/2 | 2/2 |

Aunque la configuración B reduce el truncamiento, no mejora los resultados globales de generación.

Los fragmentos más pequeños pueden dividir información necesaria para elaborar respuestas completas.

### Decisión final

Se selecciona la configuración A:

- CHUNK_SIZE = 800
- CHUNK_OVERLAP = 150
- TOP_K = 5
- MAX_CHUNKS = 1000

El índice definitivo contiene 464 fragmentos.

La decisión se basa en los resultados funcionales observados y no exclusivamente en el tamaño de los fragmentos.

El truncamiento continúa siendo una limitación técnica pendiente de optimización.

## 8. Ejemplos de evaluación

### Caso de respuesta satisfactoria

Pregunta:

¿Qué factores dificultan la conservación de la tortuga mora en Doñana?

El sistema identifica el envejecimiento y el aislamiento de la población, que impide la incorporación natural de ejemplares procedentes de poblaciones vecinas.

La información está respaldada por biodiversidad_donana.pdf, página 1.

### Caso de mejora al aumentar K

Pregunta:

¿Qué distancia tiene el carril cicloturista El Arrayán y qué lugares conecta?

Con K=2 el sistema se abstiene.

Con K=5 y la configuración de 800/150, responde que tiene una longitud de 5,635 kilómetros y conecta Hinojos con la zona del Parque Natural donde se encuentra el Camping Arrayán.

### Caso de abstención correcta

Pregunta:

¿Cuál es la capital de Japón?

Respuesta:

No dispongo de información suficiente en el corpus para responder a esta pregunta.

También se obtuvo una abstención correcta al preguntar por el número exacto de linces ibéricos nacidos en Doñana durante 2026.

Ambas preguntas quedan fuera de la información disponible en el corpus.

## 9. Robustez y gestión de errores

Se han incorporado mecanismos para controlar:

- Preguntas vacías o compuestas únicamente por espacios.
- Ausencia de la clave API.
- Errores de autenticación y permisos.
- Errores de cuota HTTP 429.
- Errores temporales del servicio.
- Fallos del modelo de embeddings local.
- Consultas sobre índices vacíos.
- Valores incorrectos de K.

Durante la primera evaluación se produjeron siete errores de cuota de Gemini.

Los resultados iniciales se conservaron y se creó un script de reanudación para recuperar exclusivamente las generaciones pendientes.

Finalmente se completaron las 24 generaciones sin errores pendientes.

La segunda evaluación también completó las 24 generaciones.

## 10. Interfaz Streamlit

La interfaz proporciona:

- Chat interactivo.
- Respuestas generadas a partir del corpus.
- Fuentes y fragmentos recuperados.
- Número de fragmentos indexados.
- TOP_K configurado.
- Número de fragmentos recuperados.
- Tiempo de respuesta.
- Modelo generativo utilizado.
- Estado técnico de la consulta.

Las métricas permiten observar el comportamiento del sistema durante su utilización.

## 11. Limitaciones y posibles mejoras

### 1. Truncamiento de embeddings

El 85,13 % de los fragmentos de la configuración seleccionada supera los 128 tokens.

Como mejora se propone utilizar fragmentación basada en tokens o un modelo de embeddings con mayor capacidad de contexto.

### 2. Recuperación insuficiente

La pregunta sobre la vera de Doñana continúa provocando una abstención no deseada con la configuración seleccionada.

Se propone incorporar búsqueda híbrida, recuperación por palabras clave o reranking.

### 3. Coincidencia documental insuficiente

En la pregunta sobre el presupuesto adicional del MITECO, la configuración seleccionada recupera la página esperada con K=5, pero no consigue generar la respuesta de 350 millones de euros.

Esto demuestra que recuperar la página correcta no garantiza disponer del fragmento necesario.

### 4. Dependencia de Gemini

La generación depende de la disponibilidad y cuota de la API.

Se propone incorporar reintentos controlados y mecanismos alternativos de generación.

### 5. Evaluación limitada

La evaluación utiliza un conjunto reducido de preguntas y métricas automáticas basadas en páginas y abstenciones.

Se ha realizado una revisión cualitativa de casos concretos, pero queda pendiente una anotación exhaustiva de relevancia y fundamentación de todos los fragmentos.

No se presentan valores de Precision@K ni porcentajes globales de fundamentación sin una revisión completa que los respalde.

## 12. Pruebas automatizadas

Se han ejecutado seis pruebas automatizadas:

| Prueba | Resultado |
|---|---|
| Pregunta vacía | Correcto |
| Clave API ausente | Correcto |
| Error HTTP 429 | Correcto |
| Error HTTP 503 | Correcto |
| Fallo de embeddings locales | Correcto |
| Errores y métricas de Streamlit | Correcto |

Resultado final: 6 de 6 pruebas superadas.

## 13. Evidencias experimentales

Los resultados se conservan en:

- entregables/resultados_evaluacion_inicial.json
- entregables/resultados_evaluacion.json
- entregables/resultados_chunking_800_150.json
- entregables/resultados_chunking_500_100.json

Estos archivos permiten consultar las respuestas, fuentes, fragmentos y métricas registradas durante los experimentos.

## 14. Conclusión

El proyecto incorpora un sistema RAG modular con recuperación vectorial local, generación mediante Gemini, persistencia en ChromaDB e interfaz Streamlit.

Las mejoras realizadas incluyen consultas CLI independientes, validación de entradas, gestión de errores, ampliación documental, métricas y evaluación comparativa.

Los experimentos justifican la elección de TOP_K=5 y la configuración de fragmentación 800/150.

El sistema demuestra capacidad para responder utilizando evidencia documental y abstenerse ante preguntas fuera del corpus, aunque todavía presenta limitaciones de recuperación y fragmentación que constituyen futuras líneas de mejora.
