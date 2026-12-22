from pathlib import Path

from research_proposal.config import Settings


def test_repository_paths_are_discoverable():
    settings = Settings.from_root(Path(__file__).parents[1])
    assert settings.papers_dir.is_dir()
    assert (settings.project_files_dir / "NOFO.pdf").is_file()
    assert (settings.project_files_dir / "Research Proposal Template.pdf").is_file()


def test_package_modules_exist():
    root = Path(__file__).parents[1] / "research_proposal"
    for name in ("config.py", "documents.py", "retrieval.py", "prompts.py", "workflow.py", "cli.py"):
        assert (root / name).is_file()
