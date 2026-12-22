"""End-to-end orchestration for the modular proposal workflow."""

import json
import logging
import re
from pathlib import Path

import tiktoken
from markdown_pdf import MarkdownPdf, Section

from .config import Settings, configure_environment, find_pdf
from .documents import load_nofo, load_pdf_text, load_research_corpus, load_template
from .models import build_models
from .prompts import evaluation_prompt, ideas_prompt, paper_summary_prompt, draft_prompt, topic_prompt
from .retrieval import build_vectorstore, retrieve_and_rank

log = logging.getLogger(__name__)


def _extract_json(text: str) -> dict:
    # Models sometimes wrap JSON in Markdown fences despite being asked not to.
    cleaned = re.sub(r"^```(?:json)?\s*", "", text.strip(), flags=re.I)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    return json.loads(cleaned)


def _paper_summaries(llm, ranked_papers, topic, max_tokens):
    try:
        encoding = tiktoken.encoding_for_model("gpt-5.6-luna")
    except KeyError:
        encoding = tiktoken.get_encoding("o200k_base")
    prompt = paper_summary_prompt(topic)
    # Reserve the remaining token budget for the paper after accounting for instructions.
    available = max(1000, max_tokens - len(encoding.encode(prompt)))
    result = []
    for source in ranked_papers:
        text = load_pdf_text(source)
        # Truncate long papers to keep each request within the model context window.
        trimmed = encoding.decode(encoding.encode(text)[:available])
        response = llm.invoke(prompt + "\n\n" + trimmed)
        result.append({"title": Path(source).name, "llm_response": response.content, "file_path": source})
    return result


def _resolve_paper_path(settings: Settings, generated_path: str) -> Path:
    """Resolve paths emitted by the model across notebook and local layouts."""
    candidate = Path(generated_path)
    if candidate.is_file():
        return candidate
    # The LLM may return a notebook path such as /content/Papers/... rather than
    # the local Windows path. Match the unique filename as a portability fallback.
    matches = list(settings.papers_dir.rglob(candidate.name))
    if len(matches) == 1:
        return matches[0]
    raise FileNotFoundError(f"Supporting paper path does not map to a local PDF: {generated_path}")


def run(settings: Settings | None = None, *, idea_number: int = 5, rebuild_index: bool = True) -> dict:
    """Run every stage and return all important outputs as a dictionary."""
    settings = settings or Settings.from_root()
    configure_environment(settings)
    llm, embeddings = build_models(settings)

    # 1. Read the funding opportunity and extract its central topic.
    _, nofo_text = load_nofo(settings)
    topic = llm.invoke(topic_prompt(nofo_text)).content.strip()

    # 2. Load, chunk, embed, and index the research archive.
    _, chunks = load_research_corpus(settings)
    vectorstore = build_vectorstore(settings, chunks, embeddings, rebuild=rebuild_index)

    # 3. Retrieve relevant chunks and roll them up into ranked source papers.
    _, ranked_papers = retrieve_and_rank(vectorstore, topic, settings.top_k)
    summaries = _paper_summaries(llm, ranked_papers, topic, settings.max_paper_tokens)
    evidence = "\n\n".join(
        f"#### {item['title']}\nFile path: {item['file_path']}\n{item['llm_response']}" for item in summaries
    )

    # 4. Generate five evidence-grounded ideas and select one for drafting.
    ideas = llm.invoke(ideas_prompt(topic, nofo_text, evidence)).content
    blocks = [block.strip() for block in ideas.split("---") if "**Idea" in block]
    if len(blocks) < 5:
        raise ValueError(f"Expected 5 idea blocks, found {len(blocks)}")
    if not 1 <= idea_number <= 5:
        raise ValueError("idea_number must be between 1 and 5")
    chosen_idea = blocks[idea_number - 1]
    cited_paths = list(dict.fromkeys(re.findall(r"(?:[A-Za-z]:[\\/]|/|content[\\/])[^\r\n;,]*?\.pdf", chosen_idea, re.I)))
    if not cited_paths:
        raise ValueError("No supporting PDF path was found in the selected idea")

    # 5. Load the selected evidence and template, then generate the concept note.
    _, template_text = load_template(settings)
    resolved_paths = [_resolve_paper_path(settings, path) for path in cited_paths]
    supporting = "\n\n".join(f"### {path.name}\n\n{load_pdf_text(path)}" for path in resolved_paths)
    draft = llm.invoke(draft_prompt(chosen_idea, supporting, nofo_text, template_text)).content
    settings.output_pdf.parent.mkdir(parents=True, exist_ok=True)
    # Save the Markdown response as a shareable PDF artifact.
    pdf = MarkdownPdf(toc_level=0)
    pdf.add_section(Section(draft))
    pdf.save(str(settings.output_pdf))

    # 6. Evaluate the draft against the NOFO criteria and return structured output.
    evaluation = _extract_json(llm.invoke(evaluation_prompt(topic, nofo_text, draft)).content)
    return {
        "topic": topic,
        "ranked_papers": ranked_papers,
        "paper_summaries": summaries,
        "ideas": ideas,
        "chosen_idea": chosen_idea,
        "cited_paths": cited_paths,
        "draft": draft,
        "draft_pdf": str(settings.output_pdf),
        "evaluation": evaluation,
    }
