import os
from fastapi import FastAPI
from contextlib import asynccontextmanager
from pydantic import BaseModel
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate

retriever = None
chain = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global retriever, chain

    ollama_host = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434")

    embeddings = OllamaEmbeddings(
        model="nomic-embed-text:latest",
        base_url=ollama_host
    )
    vectorstore = Chroma(
        persist_directory="./rag/vectorstore",
        embedding_function=embeddings
    )
    retriever = vectorstore.as_retriever(search_kwargs={"k": 4})

    prompt = ChatPromptTemplate.from_template(
        """Answer the question using only the context below.
If the answer isn't in the context, say you don't know.
Context:
{context}
Question: {question}
Answer:"""
    )
    llm = ChatOllama(
        model="qwen2.5:1.5b",
        base_url=ollama_host
    )
    chain = prompt | llm

    print("RAG chain loaded")
    yield


app = FastAPI(lifespan=lifespan)


class QueryRequest(BaseModel):
    question: str



@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/query")
def query(req: QueryRequest):
    docs = retriever.invoke(req.question)
    context = "\n\n".join(doc.page_content for doc in docs)
    response = chain.invoke({"context": context, "question": req.question})
    return {"answer": response.content}