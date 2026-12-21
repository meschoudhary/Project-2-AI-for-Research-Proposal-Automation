# Final Submission Comments

## Project: AI-Generated Research Proposal Automation

This project implements an end-to-end, AI-assisted workflow that moves from a Notice of Funding Opportunity (NOFO) to an evidence-grounded research-proposal first draft. The notebook loads and interprets the NOFO, prepares a research-paper corpus for retrieval, generates embeddings, stores the corpus in Chroma, retrieves relevant evidence, summarizes supporting papers, generates multiple research directions, and uses a selected direction to produce a structured concept note.

The completed run processed 1,813 page-level research documents, created overlapping retrieval chunks, and used semantic search to identify supporting literature. The workflow then ranked source papers by the number of retrieved chunks, summarized the selected evidence, generated five candidate ideas, and carried forward the cited papers into the drafting step. The selected concept, **"Webcam-Assisted Adaptive Support for Substance-Use-Related Mental Health Care,"** was drafted using the NOFO, supporting research, and the supplied proposal template.

The project also includes an LLM-based evaluation stage covering Innovation, Significance, Approach, and Investigator Expertise. The evaluation was successfully parsed into structured JSON and provided useful review feedback. In particular, it identified that the concept is promising but not submission-ready: the existing digital-health platform and developer partnership are not specified, the comparator and clinical-trial design require revision, the power and effect-size rationale is incomplete, and investigator, regulatory, privacy, safety, and data-sharing details are missing. These findings demonstrate the value of using the system as a faculty and grants-office decision-support tool rather than as an autonomous proposal writer.

## Additional reflections and future enhancements

- **Retrieval:** The current search uses the extracted topic and a fixed top-50 result set. Multi-query retrieval, metadata filters, reranking, and source-diversity controls would reduce over-representation of a single paper and improve evidence coverage.
- **Query construction:** The retrieval query should incorporate NOFO priorities, eligibility requirements, mechanisms, target populations, and evaluation criteria—not only the central topic.
- **Citations:** Citation recovery currently depends on regular-expression matching of file paths. Structured source metadata and verified local-path mapping would make citations more reliable and prevent unsupported references.
- **Restricted or missing content:** The workflow should record failed loads, inaccessible files, and incomplete evidence, and should clearly distinguish verified evidence from claims that require human confirmation.
- **Evaluation:** The rubric should use schema-constrained model output, validate criterion names and score ranges, and retain human review as the final authority. The current evaluation’s overall score of 2 appropriately signals that substantial scientific and administrative refinement is still required.

Overall, the project demonstrates a functioning RAG and LLM workflow for accelerating early proposal development. Its strongest contribution is the integration of funding-context analysis, evidence retrieval, idea generation, grounded drafting, and structured critique in one reproducible notebook. The resulting document should be treated as an internal first draft for expert review, not as a final grant submission.

## Submitted artifacts

- Full executed notebook export: `Project_2_Learner_FullCode.html`
- Generated proposal first draft: `Research Proposal First Draft.pdf`
