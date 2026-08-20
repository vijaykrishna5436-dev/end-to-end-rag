import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma

# -----------------------------
# 1. Load PDF
# -----------------------------
loader = PyPDFLoader("./rag/data/RAG.pdf")
documents = loader.load()
print(f"pages loaded: {len(documents)}")

# -----------------------------
# 2. Split documents
# -----------------------------
splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=100
)
chunks = splitter.split_documents(documents)
print(f"chunks created: {len(chunks)}")

# -----------------------------
# 3. Create embeddings
# -----------------------------
embeddings = OllamaEmbeddings(
    model="nomic-embed-text:latest",
    base_url=os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434")
)
print("Embeddings created")

# -----------------------------
# 4. Create Chroma DB
# -----------------------------
vectorstore = Chroma.from_documents(
    chunks, embeddings,
    persist_directory="./rag/vectorstore"
)
