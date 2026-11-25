"""Streamlit chat grounded in the lecturer-supplied handbook."""

import sys

import streamlit as st
from ollama import ResponseError

from ingest import HANDBOOK_PATH, build_index, read_handbook, split_pages
from rag_pipeline import RAGPipeline

MODES = {"hybrid": "Hybrid + reranking", "dense": "Dense baseline"}
available_modes = ["dense"] if "--baseline-only" in sys.argv[1:] else list(MODES)

st.set_page_config(page_title="Computing Handbook Assistant", page_icon="📚")
st.title("Computing Handbook Assistant")
st.caption("Ask about the lecturer’s Computing Awards Handbook. Each citation points to a PDF page.")

if "pipeline" not in st.session_state:
    st.session_state.pipeline = None
    st.session_state.chat = []
    st.session_state.index_counts = (0, 0)

with st.sidebar:
    st.header("Handbook")
    upload = st.file_uploader("Upload the lecturer’s handbook", type="pdf")
    st.caption("With no upload selected, the app uses the local copy of the same handbook.")
    if st.button("Build handbook index", type="primary"):
        try:
            with st.spinner("Reading and embedding the handbook…"):
                data = upload.getvalue() if upload is not None else HANDBOOK_PATH.read_bytes()
                pages = read_handbook(data)
                chunks = split_pages(pages)
                pipeline = RAGPipeline(build_index(chunks))
        except FileNotFoundError:
            st.error("Upload the lecturer’s handbook or place a copy in the project's handbook folder.")
        except (OSError, ValueError, ConnectionError, ResponseError) as error:
            st.error(f"Indexing failed. {error}")
        else:
            old_pipeline = st.session_state.pipeline
            st.session_state.pipeline = pipeline
            st.session_state.chat = []
            st.session_state.index_counts = (len(pages), len(chunks))
            if old_pipeline is not None:
                old_pipeline.store.delete_collection()
    if st.session_state.pipeline is not None:
        pages, chunks = st.session_state.index_counts
        st.success(f"Indexed 1 handbook · {pages} content pages · {chunks} chunks")
    st.divider()
    mode = st.radio("Retrieval mode", available_modes, format_func=MODES.__getitem__)


def show_message(message):
    with st.chat_message(message["role"]):
        st.markdown(message["text"])
        if message["role"] == "assistant":
            st.caption(MODES[message["mode"]])
            with st.expander("Handbook passages"):
                for number, chunk in enumerate(message["passages"], start=1):
                    cited = " · cited" if number in message["citations"] else ""
                    st.text(f"[{number}] Handbook PDF page {chunk.metadata['page']}{cited}")
                    st.text(chunk.page_content)


if st.session_state.pipeline is None:
    st.info("Build the handbook index to start asking questions.")
elif not st.session_state.chat:
    st.write("Try asking “How many credits is MM 1029 worth?”")

for message in st.session_state.chat:
    show_message(message)

question = st.chat_input("Ask about the handbook", disabled=st.session_state.pipeline is None,
                         max_chars=600)
if question and question.strip():
    message = {"role": "user", "text": question.strip()}
    st.session_state.chat.append(message)
    show_message(message)
    try:
        with st.spinner("Finding relevant passages…"):
            passages = st.session_state.pipeline.retrieve(message["text"], mode)
            answer = st.session_state.pipeline.answer(message["text"], passages)
    except (OSError, ValueError, ConnectionError, ResponseError) as error:
        st.error(f"Could not answer. Check that Ollama is running and both models are installed. {error}")
    else:
        reply = {"role": "assistant", "text": answer.text, "mode": mode,
                 "passages": passages, "citations": answer.citation_numbers}
        st.session_state.chat.append(reply)
        show_message(reply)
