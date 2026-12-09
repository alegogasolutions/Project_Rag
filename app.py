import streamlit as st

from src.generate import responder
from src.index import get_collection_count
from config import TOP_K, MAX_CHUNKS


st.set_page_config(
    page_title="Chatbot RAG - Doñana",
    page_icon="🌿",
    layout="wide"
)

st.title("🌿 Chatbot RAG - Parque Nacional de Doñana")

st.write(
    "Pregunta sobre el Parque Nacional de Doñana. "
    "El chatbot responderá utilizando la información "
    "disponible en su corpus documental."
)

st.sidebar.header("Configuración del sistema")

st.sidebar.metric("Fragmentos almacenados", get_collection_count())
st.sidebar.metric("TOP_K", TOP_K)
st.sidebar.metric("Máximo de fragmentos", MAX_CHUNKS)

st.sidebar.info(
    "Las respuestas se generan utilizando "
    "los documentos indexados en la base de datos."
)


def show_evidence(sources, context):
    """Muestra las fuentes y los fragmentos recuperados."""

    with st.expander("Consultar fuentes y fragmentos"):
        st.write("Fuentes recuperadas:")
        st.json(sources)

        st.write("Fragmentos recuperados:")

        for i, chunk in enumerate(context, start=1):
            st.markdown(f"**Fragmento {i}**")
            st.text(chunk)


def show_metrics(metrics, error=False):
    """Muestra las métricas reales de cada consulta."""

    st.markdown("**Métricas de la consulta**")

    st.table({
        "Métrica": [
            "TOP_K solicitado",
            "Fragmentos recuperados",
            "Tiempo de respuesta",
            "Modelo",
            "Estado técnico"
        ],
        "Valor": [
            str(metrics["k"]),
            str(metrics["fragmentos_recuperados"]),
            f"{metrics['tiempo_segundos']:.4f} s",
            metrics["modelo"],
            "Error" if error else "Correcto"
        ]
    })


def show_message(message):
    """Muestra un mensaje del historial o una nueva respuesta."""

    if message.get("error"):
        st.error(message["content"])

    else:
        st.markdown(message["content"])

        if message["role"] == "assistant" and "sources" in message:
            show_evidence(
                message["sources"],
                message["context"]
            )

    if "metricas" in message:
        show_metrics(
            message["metricas"],
            error=message.get("error", False)
        )


if "messages" not in st.session_state:
    st.session_state.messages = []


for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        show_message(message)


question = st.chat_input("Escribe tu pregunta sobre Doñana...")

if question is not None:

    question = question.strip()

    if not question:
        st.warning("La pregunta no puede estar vacía.")

    else:
        user_message = {
            "role": "user",
            "content": question
        }

        st.session_state.messages.append(user_message)

        with st.chat_message("user"):
            show_message(user_message)

        with st.chat_message("assistant"):

            with st.spinner("Consultando los documentos..."):
                result = responder(question)

            assistant_message = {
                "role": "assistant",
                "content": result["error"] or result["respuesta"],
                "sources": result["fuentes"],
                "context": result["contexto"],
                "metricas": result["metricas"],
                "error": bool(result["error"])
            }

            show_message(assistant_message)

            st.session_state.messages.append(assistant_message)
