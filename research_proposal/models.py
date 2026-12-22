"""LLM and embedding model construction."""

import logging
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from .config import Settings

log = logging.getLogger(__name__)


def build_models(settings: Settings):
    """Return the chat model and the fixed embedding model used by the workflow."""
    # The embedding model must remain unchanged when reusing an existing Chroma index.
    return (
        ChatOpenAI(model=settings.model),
        OpenAIEmbeddings(model=settings.embedding_model),
    )
