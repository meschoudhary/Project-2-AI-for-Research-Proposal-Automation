"""Prompt builders kept separate from workflow orchestration."""


def topic_prompt(nofo_text: str) -> str:
    return f"""You are an expert research funding analyst. Extract the single central research topic or subject area funded by the Notice of Funding Opportunity (NOFO) below.

Output ONLY a concise phrase of roughly 2 to 6 words. Do not write a sentence, explanation, list, agency name, or project title. Use the NOFO's own wording where it clearly names the topic. Do not invent or infer a topic that is not explicitly stated.

NOFO Document Context:
{nofo_text}"""


def paper_summary_prompt(topic: str) -> str:
    return f"""You are a research assistant specializing in academic literature for grant development. Analyze the paper below in relation to this NOFO topic: {topic}

Write approximately 250–300 words covering: (1) relevance to the NOFO and funding direction, (2) core methods, findings, or theory, (3) limitations, assumptions, or constraints, and (4) research gaps or open questions supporting a new direction.

Ground every claim in the supplied text, synthesize in your own words, and do not invent or copy. If the text is insufficient for an element, say so explicitly.

Research Paper Content:
"""


def ideas_prompt(topic: str, nofo_text: str, evidence_block: str) -> str:
    return f"""You are a research proposal strategist supporting MSRU. Generate exactly five distinct funding-aligned research ideas using only the NOFO and supplied literature evidence. Ground every idea in documented findings, methods, limitations, or gaps; do not invent requirements or findings.

Primary NOFO topic: {topic}

### NOFO Requirements / Intent
{nofo_text}

### Retrieved Research Evidence
{evidence_block}

For each idea include a concise title; a description of no more than three sentences covering objective, rationale, innovation, and impact; exact supporting paper title(s); at least two specific NOFO requirements; and the exact PDF file path.

Use this exact format and `---` as the delimiter:
**Idea 1: Title**
Title: [Concise title]
Description: [Up to three sentences]
Supporting Papers: [Exact title(s)]
NOFO Requirements Addressed: [At least two requirements]
Supporting Paper File Path: [Exact .pdf path]

Repeat through Idea 5. Do not include commentary before the first idea or after the fifth."""


def draft_prompt(chosen_idea: str, papers: str, nofo_text: str, template: str) -> str:
    return f"""You are a senior research strategist and grant-writing specialist supporting MSRU. Draft an internal working concept note—not a final submission—using only the context below.

### Selected Research Idea
{chosen_idea}
### Supporting Research Papers
{papers}
### NOFO
{nofo_text}
### Supplied Proposal Template
{template}

Preserve the template's headings and flow. Explicitly align the work to NOFO priorities, ground scientific rationale in the supplied papers, distinguish established findings from proposed work, and define measurable objectives and anticipated outcomes for a digital health pilot where supported. Do not fabricate evidence, results, credentials, budgets, eligibility, or compliance statements; use [To be completed by PI] placeholders. Output only the concept note."""


def evaluation_prompt(topic: str, nofo_text: str, draft: str) -> str:
    return f"""You are an experienced scientific grant reviewer assessing an AI-generated first-draft concept note against the NOFO and supplied context.

NOFO topic: {topic}
NOFO context:
{nofo_text}
Concept note:
{draft}

Score Innovation, Significance, Approach, and Investigator Expertise from 1 to 5. For each provide name, integer score, concise grounded justification, strengths, weaknesses, and recommendations. For Investigator Expertise explicitly state that the supplied material is insufficient and do not invent qualifications. Also provide overall_score and overall_assessment. Return valid JSON only with this schema: {{"criteria": [{{"name": "Innovation", "score": 1, "justification": "...", "strengths": [], "weaknesses": [], "recommendations": []}}], "overall_score": 1, "overall_assessment": "..."}}"""
