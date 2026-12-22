"""Configuration and project-path handling."""

from dataclasses import dataclass
import json
import os
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    # All paths are kept together so the rest of the application does not need
    # to know where the repository stores its inputs and generated artifacts.
    root: Path
    config_file: Path
    content_dir: Path
    project_files_dir: Path
    papers_dir: Path
    chroma_dir: Path
    output_pdf: Path
    model: str = "gpt-5.6-luna"
    embedding_model: str = "text-embedding-3-small"
    collection_name: str = "msru_research_archive"
    top_k: int = 50
    max_paper_tokens: int = 30_000

    @classmethod
    def from_root(cls, root: Path | None = None) -> "Settings":
        # When no root is supplied, resolve it from this package directory.
        # This makes the CLI independent of the user's current working folder.
        root = (root or Path(__file__).resolve().parents[1]).resolve()
        content = root / "content"
        project_files = content / "Project_Files"
        papers = content / "Papers"
        return cls(
            root=root,
            config_file=root / "config.json",
            content_dir=content,
            project_files_dir=project_files,
            papers_dir=papers,
            chroma_dir=root / "chroma_db",
            output_pdf=root / "Research Proposal First Draft.pdf",
        )


def configure_environment(settings: Settings) -> None:
    """Load local configuration without overwriting explicitly-set env vars."""
    # Environment variables take precedence, which is safer for deployment and
    # allows users to avoid storing credentials in config.json.
    if settings.config_file.exists():
        values = json.loads(settings.config_file.read_text(encoding="utf-8"))
        for source, target in (("API_KEY", "OPENAI_API_KEY"), ("OPENAI_API_BASE", "OPENAI_BASE_URL")):
            if values.get(source) and not os.environ.get(target):
                os.environ[target] = values[source]
    if not os.environ.get("OPENAI_API_KEY"):
        raise RuntimeError("OPENAI_API_KEY is not configured. Set it or add API_KEY to config.json.")


def find_pdf(directory: Path, filename: str) -> Path:
    # rglob also supports the extra directory level created by some archives.
    matches = list(directory.rglob(filename))
    if not matches:
        raise FileNotFoundError(f"Could not find {filename!r} under {directory}")
    return matches[0]
