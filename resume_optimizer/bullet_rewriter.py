import json
import re
from typing import List
from .models import Experience, Project, JDAnalysis
from .ai_client import chat

BATCH_PROMPT = """You are an expert resume writer. Rewrite all bullet points below to better align with the job description.

JOB TITLE: {job_title}
KEY REQUIREMENTS: {key_requirements}
ATS KEYWORDS: {ats_keywords}

RESUME SECTIONS TO REWRITE:
{sections}

Rules:
1. NEVER fabricate companies, projects, technologies, or metrics not in the original
2. Keep factual accuracy — only enhance language and emphasis
3. Use strong action verbs (Architected, Delivered, Optimized, Led, Reduced, etc.)
4. Naturally incorporate relevant JD keywords where they genuinely apply
5. Prefer quantified achievements where numbers already exist
6. Keep each bullet concise (1-2 lines max)

Return ONLY a JSON object mapping each section key to an array of rewritten bullets.
The keys and bullet counts must exactly match the input. No explanation.

Example format:
{{
  "exp_0": ["Rewritten bullet 1", "Rewritten bullet 2"],
  "exp_1": ["Rewritten bullet 1"],
  "proj_0": ["Rewritten bullet 1"]
}}
"""


async def rewrite_all_bullets(
    experiences: List[Experience],
    projects: List[Project],
    jd: JDAnalysis,
) -> tuple:
    """
    Rewrite all bullets across all experience and project entries in ONE AI call.
    Returns (updated_experiences, updated_projects).
    """
    # Build sections dict
    sections = {}
    for i, exp in enumerate(experiences):
        if exp.bullets:
            key = f"exp_{i}"
            sections[key] = {
                "label": f"{exp.role} at {exp.company}",
                "bullets": exp.bullets,
            }
    for i, proj in enumerate(projects):
        if proj.bullets:
            key = f"proj_{i}"
            sections[key] = {
                "label": f"Project: {proj.name}",
                "bullets": proj.bullets,
            }

    if not sections:
        return experiences, projects

    # Format sections for prompt
    sections_text = ""
    for key, val in sections.items():
        bullets_text = "\n".join(f"  {j+1}. {b}" for j, b in enumerate(val["bullets"]))
        sections_text += f'\n[{key}] {val["label"]}:\n{bullets_text}\n'

    key_requirements = ", ".join((jd.required_skills + jd.tools_technologies)[:12])
    ats_keywords = ", ".join(jd.ats_keywords[:10])

    prompt = BATCH_PROMPT.format(
        job_title=jd.job_title,
        key_requirements=key_requirements,
        ats_keywords=ats_keywords,
        sections=sections_text,
    )

    response = await chat(prompt, max_tokens=4096)
    text = response.strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-z]*\n?", "", text)
        text = re.sub(r"\n?```$", "", text)

    try:
        rewritten_map = json.loads(text)
    except (json.JSONDecodeError, ValueError):
        # Fallback: return originals unchanged
        return experiences, projects

    # Apply rewrites back
    updated_experiences = list(experiences)
    for i, exp in enumerate(experiences):
        key = f"exp_{i}"
        if key in rewritten_map:
            new_bullets = rewritten_map[key]
            if isinstance(new_bullets, list) and len(new_bullets) == len(exp.bullets):
                updated_experiences[i] = exp.model_copy(update={"bullets": new_bullets})

    updated_projects = list(projects)
    for i, proj in enumerate(projects):
        key = f"proj_{i}"
        if key in rewritten_map:
            new_bullets = rewritten_map[key]
            if isinstance(new_bullets, list) and len(new_bullets) == len(proj.bullets):
                updated_projects[i] = proj.model_copy(update={"bullets": new_bullets})

    return updated_experiences, updated_projects
