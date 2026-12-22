"""Command-line entry point for the full workflow."""

import argparse
import json
import logging
from pathlib import Path
from .config import Settings
from .workflow import run


def main() -> None:
    # CLI options keep the expensive workflow configurable without code changes.
    parser = argparse.ArgumentParser(description="Run the full research proposal automation workflow")
    parser.add_argument("--idea", type=int, default=5, help="Idea to develop (1-5)")
    parser.add_argument("--reuse-index", action="store_true", help="Reuse the persisted Chroma index")
    parser.add_argument("--root", help="Project root; defaults to the repository root")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO if args.verbose else logging.WARNING, format="%(levelname)s %(message)s")
    settings = Settings.from_root(Path(args.root)) if args.root else Settings.from_root()
    # By default rebuild the index; --reuse-index skips the embedding step when safe.
    result = run(settings, idea_number=args.idea, rebuild_index=not args.reuse_index)
    print(f"Topic: {result['topic']}")
    print(f"Ranked papers: {len(result['ranked_papers'])}")
    print(f"Draft PDF: {result['draft_pdf']}")
    print("Evaluation:")
    print(json.dumps(result["evaluation"], indent=2))


if __name__ == "__main__":
    main()
