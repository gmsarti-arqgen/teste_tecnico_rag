from dotenv import load_dotenv

load_dotenv()

import streamlit as st
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from agent import build_agent

st.set_page_config(page_title="RAG Agent", page_icon="🤖", layout="centered")


@st.cache_resource(show_spinner="Loading knowledge base...")
def get_agent():
    return build_agent()


agent, vectorstore = get_agent()

with st.sidebar:
    st.header("Knowledge base")
    uploaded = st.file_uploader("Upload a document", type=["txt", "md"])
    if uploaded:
        if "indexed_files" not in st.session_state:
            st.session_state.indexed_files = set()
        if uploaded.name not in st.session_state.indexed_files:
            text = uploaded.read().decode("utf-8")
            splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
            chunks = splitter.split_documents(
                [Document(page_content=text, metadata={"source": uploaded.name})]
            )
            vectorstore.add_documents(chunks)
            st.session_state.indexed_files.add(uploaded.name)
            st.success(f"Added **{uploaded.name}** ({len(chunks)} chunks)")
        else:
            st.info(f"**{uploaded.name}** already indexed")

st.title("RAG Agent")
st.caption("Teste técnico - Rennan")

if "history" not in st.session_state:
    st.session_state.history: list[dict] = []

for msg in st.session_state.history:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

if prompt := st.chat_input("Ask something..."):
    st.session_state.history.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            langchain_messages = [
                ("human" if m["role"] == "user" else "assistant", m["content"])
                for m in st.session_state.history
            ]
            result = agent.invoke({"messages": langchain_messages})
            answer = result["messages"][-1].content

        st.write(answer)

    st.session_state.history.append({"role": "assistant", "content": answer})
