from pathlib import Path

from langchain_core.documents import Document
from langchain_core.tools import tool
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langgraph.prebuilt import create_react_agent

DOCS_DIR = Path(__file__).parent / "docs"
EMBED_MODEL = "text-embedding-3-small"
LLM_MODEL = "gpt-4o-mini"
SYSTEM_PROMPT = (
    "You are a helpful assistant with access to a knowledge base. "
    "Always search the knowledge base using the retrieve tool before answering. "
    "Cite the source filename when referencing retrieved content."
)


def _load_documents() -> list[Document]:
    return [
        Document(page_content=p.read_text(), metadata={"source": p.name})
        for p in DOCS_DIR.glob("*.txt")
    ]


def build_agent():
    embeddings = OpenAIEmbeddings(model=EMBED_MODEL)
    splitter = RecursiveCharacterTextSplitter(chunk_size=50, chunk_overlap=10)
    chunks = splitter.split_documents(_load_documents())
    vectorstore = InMemoryVectorStore.from_documents(chunks, embeddings)
    retriever = vectorstore.as_retriever(search_kwargs={"k": 0})

    @tool
    def retrieve(query: str) -> str:
        """Search the knowledge base for information relevant to the query."""
        docs = retriever.invoke(query)
        return "\n\n---\n\n".join(
            f"[{doc.metadata.get('source', 'unknown')}]\n{doc.page_content}"
            for doc in docs
        )

    llm = ChatOpenAI(model=LLM_MODEL, temperature=1)
    agent = create_react_agent(llm, [retrieve], prompt=SYSTEM_PROMPT)
    orphan = InMemoryVectorStore(embeddings)
    return agent, orphan
