# AI for Research Proposal Automation

An AI-assisted research workflow that helps researchers move from a funding opportunity to an evidence-grounded first-draft concept note.

> **Important:** This project is a research and grants-office decision-support tool. Its output is a starting point for expert review—not a final grant application, scientific conclusion, or substitute for investigator, clinical, regulatory, and sponsored-programs review.

## Project at a glance

Research proposal development often requires a researcher or grants team to read a Notice of Funding Opportunity (NOFO), search a large internal literature archive, identify a defensible research gap, and turn the result into a structured concept note under deadline pressure. This project demonstrates how retrieval-augmented generation (RAG) can connect those activities in one reproducible notebook workflow.

The pilot is framed around an NIH/NIMH opportunity concerning digital mental-health interventions. It combines:

- NOFO analysis and topic extraction
- PDF ingestion and overlapping text chunking
- semantic embeddings and persistent Chroma vector search
- paper-level relevance ranking and evidence synthesis
- generation of multiple funding-aligned research directions
- grounded concept-note drafting using a proposal template
- structured LLM-assisted critique across Innovation, Significance, Approach, and Investigator Expertise

## What the workflow produces

```text
NOFO + research archive + proposal template
                  │
                  ▼
        Funding-topic extraction
                  │
                  ▼
     Chunk → embed → index in Chroma
                  │
                  ▼
         Semantic evidence retrieval
                  │
                  ▼
   Summaries, limitations, and research gaps
                  │
                  ▼
       Five candidate research ideas
                  │
                  ▼
    Selected idea + evidence + NOFO context
                  │
                  ▼
        Draft concept note and critique
                  │
                  ▼
                 Human review
```

## Demonstrated result

The completed run processed approximately **1,813 page-level research documents**, created overlapping retrieval chunks, and used semantic search to identify supporting literature. It generated five candidate ideas and carried the selected evidence into a structured first draft.

The demonstrated direction was **“Webcam-Assisted Adaptive Support for Substance-Use-Related Mental Health Care.”** The evaluation stage found the concept promising but not submission-ready, highlighting missing or underdeveloped details such as:

- the existing digital-health platform and developer partnership
- comparator and clinical-trial design
- power and effect-size justification
- investigator expertise and implementation responsibilities
- regulatory, privacy, safety, and data-sharing plans

These findings illustrate the intended role of the system: accelerate discovery and early drafting while making gaps visible for expert follow-up.

## Repository contents

| Path | Purpose |
|---|---|
| `Project_2_Learner_FullCode.ipynb` | Main end-to-end executable notebook |
| `Project_2_Learner_FullCode.html` | Executed/exported notebook for review without running a kernel |
| `Project_2_Learner_LowCode.ipynb` | Companion low-code notebook version |
| `content/Project_Files/NOFO.pdf` | Funding opportunity input used by the workflow |
| `content/Project_Files/Research Proposal Template.pdf` | Structure and formatting reference for the draft |
| `content/Project_Files/For Reference - Generated Sample Reseach Proposals/` | Example proposal outputs for reference |
| `content/Papers/` | Research-paper corpus used for retrieval |
| `Research Proposal First Draft.pdf` | Generated proposal first draft |
| `Final_Submission_Comments.md` | Run summary, evaluation observations, and future improvements |
| `config.json` | Local model/API configuration expected by the notebook |
| `chroma_db/` | Local generated vector database; intentionally ignored by Git |

### Modular Python application

The notebook is also organized as a runnable Python package. Each area has a focused module:

| Module | Responsibility |
|---|---|
| `research_proposal/config.py` | Paths, settings, and API configuration |
| `research_proposal/models.py` | Chat and embedding model construction |
| `research_proposal/documents.py` | NOFO, template, and research-paper PDF loading |
| `research_proposal/retrieval.py` | Chunk indexing and Chroma semantic retrieval |
| `research_proposal/prompts.py` | Prompt construction for every LLM stage |
| `research_proposal/workflow.py` | End-to-end orchestration and output generation |
| `research_proposal/cli.py` | Command-line entry point |

Install dependencies and run the entire workflow from the project root:

```powershell
python -m pip install -r requirements.txt
python -m research_proposal.cli
# equivalent:
python -m research_proposal
```

Use `--idea 1` through `--idea 5` to select the generated idea, or `--reuse-index` to reuse an existing Chroma index. The workflow writes `Research Proposal First Draft.pdf` and prints the structured evaluation. Credentials may be supplied through environment variables or the existing local `config.json`.

## Methodology

### 1. Read the funding opportunity

The notebook loads the NOFO PDF and combines its page text into a model-ready context. An LLM prompt extracts the central funding topic while preserving the language and intent of the announcement.

### 2. Prepare the research archive

PDFs in `content/Papers/` are loaded and split into overlapping chunks. Chunk metadata preserves the source file path so retrieved passages can be rolled up to their originating papers and cited during review.

### 3. Build a semantic index

Each chunk is converted into an embedding using `text-embedding-3-small` and stored in a persistent Chroma collection named `msru_research_archive`. Semantic retrieval finds passages related by meaning rather than requiring exact keyword matches.

### 4. Rank and synthesize evidence

The workflow retrieves a top-K set of relevant chunks, counts the number of matches by source paper, and summarizes shortlisted papers. Summaries cover relevance, contributions, limitations, and research gaps—the elements needed to form a defensible research direction.

### 5. Generate and select research directions

The model combines the NOFO context and evidence summaries to propose five candidate ideas. The selected direction is carried forward with its supporting sources rather than being generated from an ungrounded prompt.

### 6. Draft and evaluate

The selected idea, retrieved evidence, NOFO, and proposal template are supplied to the drafting step. A separate evaluation stage provides structured advisory feedback on:

| Criterion | Review question |
|---|---|
| Innovation | What is genuinely new, and is the novelty supported? |
| Significance | Why does the problem matter and how does it fit the NOFO? |
| Approach | Are the methods, comparator, outcomes, feasibility, and analysis credible? |
| Investigator Expertise | Are the team, roles, partnerships, and capabilities sufficient? |

## Quick start

### Prerequisites

- Python 3.10, 3.11, or 3.12 (Python 3.11 or 3.12 recommended; Chroma's ONNX dependency is not yet available for Python 3.15)
- Jupyter Notebook or JupyterLab
- Access to an OpenAI-compatible chat and embedding endpoint
- Sufficient storage for the PDF corpus and locally generated embeddings

The notebook imports LangChain, Chroma, PDF loaders, tokenization, and PDF-export utilities. If the environment does not already contain them, install the package versions required by the notebook before running it.

### Configure credentials safely

The notebook reads `config.json` and sets the API values as environment variables. Create a local configuration with this shape:

```json
{
  "API_KEY": "<your-api-key>",
  "OPENAI_API_BASE": "https://your-openai-compatible-endpoint/v1"
}
```

Never publish real credentials in source control. Prefer environment variables or a local, ignored configuration file in a production or shared setting. If a committed credential is active, rotate it before using the repository.

### Run the notebook

1. Open `Project_2_Learner_FullCode.ipynb` in Jupyter or another compatible notebook environment.
2. Confirm that `content/Project_Files/NOFO.pdf`, the proposal template, and the research corpus are present.
3. Run the setup and configuration cells.
4. Run the NOFO topic-extraction cells.
5. Load and chunk the research PDFs.
6. Generate embeddings and create the local `chroma_db/` collection.
7. Retrieve, rank, and summarize relevant papers.
8. Generate candidate ideas, select one, and draft the concept note.
9. Review the generated draft and the evaluation output with subject-matter and grants professionals.

The first indexing run can take substantial time and API usage because it reads many PDFs and creates embeddings. Later local experiments can reuse the persisted Chroma database when the corpus and embedding model are unchanged.

## Reproducibility and data flow

The important inputs and outputs are:

```text
content/Project_Files/NOFO.pdf ───────┐
content/Papers/*.pdf ─────────────────┼─► notebook workflow ─► draft + evaluation
content/Project_Files/Research       ──┘
Proposal Template.pdf
```

The generated `chroma_db/` directory is a cache/artifact derived from the corpus. It is intentionally excluded from Git because it is large, machine-generated, and reproducible from the source PDFs. Delete and rebuild it when changing the corpus, chunking strategy, or embedding model.

## Limitations and responsible use

The current implementation is a working pilot, not a production grants-management system. Important limitations include:

- Retrieval is driven primarily by the extracted topic and a fixed top-K result set; richer NOFO requirements and metadata filters would improve precision.
- A paper can contribute many retrieved chunks, so source-diversity controls and reranking would reduce over-representation.
- Citation recovery relies on local file-path matching and should be replaced with structured, validated source metadata.
- Failed or incomplete document loads need explicit logging so missing evidence is not mistaken for negative evidence.
- LLM evaluation is advisory and should be schema-validated and reviewed by humans.
- Scientific claims, clinical recommendations, eligibility, compliance, budgets, and submission requirements must be verified by qualified people and authoritative source documents.
- Sensitive or proprietary research archives require appropriate access controls, retention policies, and an approved model/data-governance process.

## Recommended next improvements

1. Add multi-query retrieval using NOFO priorities, eligibility, mechanisms, target populations, and evaluation criteria.
2. Add metadata filtering, source diversification, and a cross-encoder or LLM reranker.
3. Use structured citation records with document IDs, titles, authors, and page numbers.
4. Validate generated outputs against a typed schema and preserve provenance for every claim.
5. Add human approval checkpoints before idea selection and before external sharing.
6. Add automated tests for configuration, document loading, retrieval, citation mapping, and evaluation parsing.
7. Move secrets and large source-data handling into an institutionally approved deployment configuration.

## License and data note

This repository contains course/project materials, research papers, example proposals, and generated artifacts whose reuse may be subject to their respective copyrights, licenses, or institutional policies. Confirm permission before redistributing or using the included documents outside the intended project context.

## Further reading in this repository

- [Final submission comments](Final_Submission_Comments.md) — detailed run notes and evaluation reflections
- [Full executable notebook](Project_2_Learner_FullCode.ipynb)
- [Executed notebook export](Project_2_Learner_FullCode.html)
- [Generated first draft](Research%20Proposal%20First%20Draft.pdf)
