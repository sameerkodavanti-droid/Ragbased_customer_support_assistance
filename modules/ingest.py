"""
modules/ingest.py - PDF Ingestion & Vector Store Builder
"""

import os
from langchain_community.document_loaders import PyPDFLoader
try:
    from langchain_text_splitters import RecursiveCharacterTextSplitter
except ImportError:
    from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma


def get_embeddings():
    """
    Returns the appropriate embedding model based on LLM_PROVIDER.
    - openai → OpenAIEmbeddings (requires paid API key)
    - groq   → HuggingFace sentence-transformers (FREE, local, no API key needed!)
    - ollama → OllamaEmbeddings (FREE, local)
    """
    provider = os.getenv("LLM_PROVIDER", "openai").lower()

    if provider == "ollama":
        from langchain_ollama import OllamaEmbeddings
        model = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")
        print(f"  [Embeddings] Using Ollama model: {model}")
        return OllamaEmbeddings(model=model)

    elif provider == "groq":
        # Groq has no embedding API, so we use a free HuggingFace model locally.
        # Downloads ~90MB on first run, then cached forever.
        try:
            from langchain_huggingface import HuggingFaceEmbeddings
        except ImportError:
            raise ImportError(
                "\n[ERROR] Missing package. Run:\n"
                "  pip install langchain-huggingface sentence-transformers\n"
            )
        model = "all-MiniLM-L6-v2"
        print(f"  [Embeddings] Using HuggingFace (local, free): {model}")
        print("  (First run will download ~90MB model — please wait)")
        return HuggingFaceEmbeddings(model_name=model)

    else:
        # OpenAI — requires a real OPENAI_API_KEY in .env
        from langchain_openai import OpenAIEmbeddings
        print("  [Embeddings] Using OpenAI text-embedding-3-small")
        return OpenAIEmbeddings(model="text-embedding-3-small")


def ingest_pdf(pdf_path: str, persist_dir: str = "./chroma_db"):
    """
    Load PDF -> Chunk -> Embed -> Store in ChromaDB.
    Skips re-ingestion if ChromaDB already exists on disk.
    """
    embeddings = get_embeddings()

    # If ChromaDB already exists, load it (skip re-embedding for speed)
    if os.path.exists(persist_dir) and os.listdir(persist_dir):
        print(f"  [OK] Found existing ChromaDB at '{persist_dir}' — loading it.")
        vectorstore = Chroma(
            persist_directory=persist_dir,
            embedding_function=embeddings
        )
        count = vectorstore._collection.count()
        print(f"  [OK] Loaded {count} document chunks from ChromaDB.")
        return vectorstore

    # Step 1: Load PDF
    print(f"  [1/3] Loading PDF: {pdf_path}")
    loader = PyPDFLoader(pdf_path)
    pages = loader.load()
    print(f"  -> Loaded {len(pages)} page(s).")

    # Step 2: Split into chunks
    print("  [2/3] Splitting text into chunks...")
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100,
        separators=["\n\n", "\n", ".", " ", ""]
    )
    chunks = splitter.split_documents(pages)
    print(f"  -> Created {len(chunks)} chunk(s).")

    # Step 3: Embed and store
    print("  [3/3] Generating embeddings and storing in ChromaDB...")
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=persist_dir
    )
    count = vectorstore._collection.count()
    print(f"  [OK] Stored {count} chunks in ChromaDB at '{persist_dir}'.")
    return vectorstore
