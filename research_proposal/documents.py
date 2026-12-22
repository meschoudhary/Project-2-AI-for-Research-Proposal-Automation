"""PDF loading, text extraction, and chunking."""

from pathlib import Path
from langchain_community.document_loaders import PyPDFDirectoryLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from .config import Settings, find_pdf


def load_nofo(settings: Settings) -> tuple[Path, str]:
    # The NOFO is the primary input: its topic and requirements guide all later steps.
    path = find_pdf(settings.project_files_dir, "NOFO.pdf")
    pages = PyPDFLoader(str(path)).load()
    return path, "\n\n".join(page.page_content for page in pages)


def load_research_corpus(settings: Settings):
    if not settings.papers_dir.exists():
        raise FileNotFoundError(f"Research paper directory does not exist: {settings.papers_dir}")
    # Keep page metadata while loading; source metadata is later used to rank papers.
    documents = PyPDFDirectoryLoader(str(settings.papers_dir)).load()
    # Overlap helps preserve context when a relevant sentence crosses a chunk boundary.
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150,
        separators=["\n\n", "\n", " ", ""],
    )
    return documents, splitter.split_documents(documents)


def load_pdf_text(path: str | Path) -> str:
    # "single" combines pages so the LLM receives one continuous paper context.
    pages = PyPDFLoader(str(path), mode="single").load()
    return pages[0].page_content


def load_template(settings: Settings) -> tuple[Path, str]:
    # The template controls the structure of the generated concept note.
    path = find_pdf(settings.project_files_dir, "Research Proposal Template.pdf")
    return path, load_pdf_text(path)
