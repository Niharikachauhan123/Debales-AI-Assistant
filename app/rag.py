import json
import os
import shutil
from typing import List, Tuple

from langchain_core.documents import Document
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.config import SCRAPED_DATA_PATH, CHROMA_DIR, RAG_DISTANCE_THRESHOLD


embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)


def load_scraped_documents() -> list[Document]:
    if not os.path.exists(SCRAPED_DATA_PATH):
        raise FileNotFoundError("Scraped data not found. Run: python -m app.scraper")

    with open(SCRAPED_DATA_PATH, "r", encoding="utf-8") as file:
        pages = json.load(file)

    documents = []

    for page in pages:
        content = page.get("content", "").strip()

        if not content:
            continue

        documents.append(
            Document(
                page_content=content,
                metadata={
                    "url": page.get("url", ""),
                    "title": page.get("title", ""),
                },
            )
        )

    if not documents:
        raise ValueError("No valid scraped documents found. Scraping may have failed.")

    return documents


def build_vectorstore(reset: bool = True):
    if reset and os.path.exists(CHROMA_DIR):
        shutil.rmtree(CHROMA_DIR)

    documents = load_scraped_documents()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=900,
        chunk_overlap=180,
        separators=["\n\n", "\n", ".", " ", ""],
    )

    chunks = splitter.split_documents(documents)

    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embedding_model,
        persist_directory=CHROMA_DIR,
    )

    print(f"Created vector database with {len(chunks)} chunks.")
    return vectorstore


def get_vectorstore():
    if not os.path.exists(CHROMA_DIR) or not os.listdir(CHROMA_DIR):
        return build_vectorstore(reset=False)

    return Chroma(
        persist_directory=CHROMA_DIR,
        embedding_function=embedding_model,
    )


def retrieve_debales_context(question: str, k: int = 5) -> tuple[str, list[str], bool]:
    vectorstore = get_vectorstore()
    docs_with_scores: List[Tuple[Document, float]] = vectorstore.similarity_search_with_score(question, k=k)

    if not docs_with_scores:
        return "", [], False

    good_docs = [
        (doc, score)
        for doc, score in docs_with_scores
        if score <= RAG_DISTANCE_THRESHOLD
    ]

    if not good_docs:
        return "", [], False

    context_blocks = []
    sources = []

    for doc, score in good_docs:
        source = doc.metadata.get("url", "Unknown source")
        title = doc.metadata.get("title", "Untitled")

        if source and source not in sources:
            sources.append(source)

        context_blocks.append(
            f"Title: {title}\n"
            f"Source: {source}\n"
            f"Retrieval Distance: {score}\n"
            f"Content: {doc.page_content}"
        )

    return "\n\n---\n\n".join(context_blocks), sources, True


if __name__ == "__main__":
    build_vectorstore(reset=True)
