# Fuentes documentales del RAG de Doñana

## Corpus documental

El corpus está compuesto por cuatro documentos PDF y un archivo CSV de preguntas frecuentes.

| Archivo                               | Temática                                 | Formato |
| ------------------------------------- | ---------------------------------------- | ------- |
| informacion_general_donana.pdf        | Información general del parque           | PDF     |
| biodiversidad_donana.pdf              | Biodiversidad, reptiles y anfibios       | PDF     |
| desarrollo_sostenible_donana_2023.pdf | Desarrollo territorial sostenible        | PDF     |
| marisma_donana.pdf                    | Marisma y conocimientos tradicionales    | PDF     |
| faq_donana.csv                        | Preguntas frecuentes y fuentes oficiales | CSV     |

## Fuentes de las preguntas frecuentes

- MITECO: recomendaciones para visitantes.
- MITECO: accesos al Parque Nacional.
- MITECO: itinerarios.
- UNESCO: ficha del Parque Nacional de Doñana como Patrimonio Mundial.
- Ramsar: ficha informativa del humedal de Doñana.

Las referencias URL se encuentran en la columna `fuente` del archivo CSV.

## Independencia documental

Las preguntas frecuentes se han elaborado utilizando fuentes externas al PDF original. La evaluación se realizará mediante preguntas redactadas de forma independiente, evitando copiar literalmente las preguntas de la FAQ.

## Características del corpus

- Archivos documentales: 5.
- Páginas PDF: 95.
- Registros CSV: 12.
- Documentos cargados: 107.
- Fragmentos indexados: 464.
- Tamaño de fragmento: 800 caracteres.
- Solapamiento: 150 caracteres.

## Uso y limitaciones

El corpus se utiliza con fines académicos. Algunos documentos contienen información histórica que no necesariamente refleja la situación actual del espacio natural.

Las referencias bibliográficas completas y las condiciones de redistribución de los PDF están pendientes de revisión.

## Metadatos de los documentos PDF

### Información general de Doñana

- Archivo: informacion_general_donana.pdf
- Título: Información General Doñana.
- Fecha de creación del PDF: 30/04/2020.
- Páginas: 19.

### Biodiversidad de Doñana

- Archivo: biodiversidad_donana.pdf
- Autor institucional según metadatos: Ministerio de Medio Ambiente.
- Fecha de creación del PDF: 17/04/2006.
- Páginas: 2.

### Desarrollo sostenible de Doñana

- Archivo: desarrollo_sostenible_donana_2023.pdf
- Fecha de creación del PDF: 27/11/2023.
- Páginas: 59.

### Marisma de Doñana

- Archivo: marisma_donana.pdf
- Publicación: Inventario español de los conocimientos
  tradicionales relativos a la biodiversidad.
- NIPO: 280-14-163-4.
- Fecha de creación del PDF: 24/02/2015.
- Páginas: 15.

## Condiciones de reutilización

Aviso legal del MITECO consultado el 10/12/2026:

https://www.miteco.gob.es/es/atencion-al-ciudadano/aviso-legal.html

El Ministerio permite reutilizar sus contenidos citando
la fuente original y respetando los derechos de terceros.

Este proyecto tiene una finalidad académica y no cuenta
con patrocinio ni respaldo institucional del Ministerio.

Se conservan los documentos y sus metadatos originales.

## Descarga y reproducción del corpus

Para reconstruir el corpus documental completo, descargar
los siguientes documentos oficiales del MITECO y guardarlos
en la carpeta `data/` con los nombres indicados.

### Información general de Doñana

Nombre: informacion_general_donana.pdf

URL:
https://www.miteco.gob.es/content/dam/miteco/es/parques-nacionales-oapn/red-parques-nacionales/parques-nacionales/informacion-general-donana_tcm30-446294.pdf

### Biodiversidad de Doñana

Nombre: biodiversidad_donana.pdf

URL:
https://www.miteco.gob.es/content/dam/miteco/es/biodiversidad/temas/conservacion-de-especies-amenazadas/DONANA_tcm30-195287.pdf

### Desarrollo sostenible de Doñana

Nombre: desarrollo_sostenible_donana_2023.pdf

URL:
https://www.miteco.gob.es/content/dam/miteco/es/ministerio/planes-estrategias/marco-actuaciones-donana/Marco%20Desarrollo%20Sostenible%20Do%C3%B1ana%20DIGITAL%202023.pdf

### Marisma de Doñana

Nombre: marisma_donana.pdf

URL:
https://www.miteco.gob.es/content/dam/miteco/es/biodiversidad/temas/inventarios-nacionales/iect_marisma_de_donana_tcm30-164142.pdf

## Reconstrucción del índice

Una vez descargados los documentos e instaladas las
dependencias, ejecutar desde la raíz del proyecto:

    python main.py --index

Resultados esperados con las versiones originales del corpus:

- 5 archivos documentales.
- 95 páginas PDF.
- 12 registros CSV.
- 107 documentos cargados.
- 464 fragmentos indexados.
- Embeddings de 384 dimensiones.
