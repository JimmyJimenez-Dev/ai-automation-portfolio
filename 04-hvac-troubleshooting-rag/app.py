import time

import streamlit as st

from src.generate import CHAT_MODEL, ask_question
from src.ingest import EMBEDDING_MODEL
from src.query import TOP_K


st.set_page_config(
    page_title="HVAC Troubleshooting RAG Assistant",
    page_icon="🔧",
    layout="wide",
)


def clear_chat():
    """Clear this session's messages without changing the database."""
    st.session_state.messages = []


def render_result(result, elapsed_seconds):
    """Display a validated answer, citations, and retrieval diagnostics."""

    st.markdown(result["answer"])

    if not result["citations_valid"]:
        st.warning(
            "The generated answer did not pass citation validation."
        )

    retrieval = result["retrieval"]
    context = retrieval["context_chunks"]
    chunks_by_id = {chunk["id"]: chunk for chunk in context}

    with st.expander("Sources cited"):
        if not result["sources"]:
            st.caption("No sources were cited.")

        for source in result["sources"]:
            st.markdown(
                f"**{source['title']} – {source['section']}**"
            )
            st.caption(source["source"])

            chunk = chunks_by_id.get(source["chunk_id"])
            if chunk:
                st.markdown(chunk["text"])

            st.divider()

    with st.expander("Retrieval diagnostics"):
        st.caption(
            "Similarity is a ranking score, not a confidence percentage."
        )

        semantic = retrieval["semantic_chunks"]
        safety = retrieval["safety_chunks"]

        st.write(f"Semantic chunks: {len(semantic)}")
        st.write(f"Safety chunks: {len(safety)}")
        st.write(f"Unique context chunks: {len(context)}")

        st.markdown("**Semantic retrieval**")

        for rank, chunk in enumerate(semantic, start=1):
            metadata = chunk["metadata"]

            st.markdown(
                f"**{rank}. {metadata['title']} – "
                f"{metadata['section']}**"
            )
            st.caption(
                f"{metadata['source']} | "
                f"Distance: {chunk['distance']:.4f} | "
                f"Similarity: {chunk['similarity']:.4f}"
            )
            st.markdown(chunk["text"])
            st.divider()

        st.markdown("**Safety retrieval (metadata filtering)**")

        for chunk in safety:
            metadata = chunk["metadata"]
            st.markdown(
                f"- {metadata['title']} – {metadata['section']}"
            )

    with st.expander("Generation metrics"):
        usage = result["usage"]
        col1, col2, col3 = st.columns(3)

        col1.metric("Input tokens", usage["input_tokens"])
        col2.metric("Output tokens", usage["output_tokens"])
        col3.metric("Total tokens", usage["total_tokens"])

        st.caption("Generation tokens only; embedding tokens are excluded.")
        st.write(f"Response time: {elapsed_seconds:.2f} seconds")
        st.write(f"Abstained: {result['abstained']}")
        st.write(f"Citations valid: {result['citations_valid']}")


# Initialize the chat history once per session.
if "messages" not in st.session_state:
    st.session_state.messages = []


# Sidebar configuration
with st.sidebar:
    st.header("Configuration")

    st.caption("Embedding model")
    st.code(EMBEDDING_MODEL, language=None)

    st.caption("Generation model")
    st.code(CHAT_MODEL, language=None)

    top_k = st.slider(
        "Top-K semantic chunks",
        min_value=1,
        max_value=max(10, TOP_K),
        value=max(1, TOP_K),
        help="Number of semantic chunks retrieved per question.",
    )

    st.button("Clear chat", on_click=clear_chat)
    st.caption("Clearing the chat does not delete the indexed documents.")


# Main chat interface
st.title("HVAC Troubleshooting RAG Assistant")
st.caption("Answers grounded in the HVAC knowledge base.")

st.info(
    "For informational use by trained HVAC technicians. "
    "Follow manufacturer instructions and applicable safety requirements. "
    "Questions and retrieved excerpts are sent to OpenAI for processing."
)

if not st.session_state.messages:
    st.markdown("**Example questions**")
    st.markdown(
        "- Why is my evaporator coil freezing?\n"
        "- What can cause a compressor to hum without starting?\n"
        "- How do I calculate superheat and subcooling?"
    )


# Redisplay previous messages after Streamlit reruns the script.
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        if "result" in message:
            render_result(
                message["result"],
                message["elapsed_seconds"],
            )
        else:
            st.markdown(message["content"])


# Only a new submission triggers the RAG pipeline.
prompt = st.chat_input("Ask an HVAC troubleshooting question...")

if prompt:
    question = prompt.strip()

    if not question:
        st.warning("Please enter a question.")
        st.stop()

    st.session_state.messages.append({
        "role": "user",
        "content": question,
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        try:
            with st.spinner("Retrieving documents and generating an answer..."):
                start_time = time.perf_counter()
                result = ask_question(question, top_k=top_k)
                elapsed_seconds = time.perf_counter() - start_time
        except Exception as error:
            # Do not expose credentials or raw API requests in the UI.
            message = (
                f"Request failed ({type(error).__name__}). "
                "Check your configuration and API availability."
            )
            st.error(message)
            st.session_state.messages.append({
                "role": "assistant",
                "content": message,
            })
        else:
            render_result(result, elapsed_seconds)
            st.session_state.messages.append({
                "role": "assistant",
                "result": result,
                "elapsed_seconds": elapsed_seconds,
            })
