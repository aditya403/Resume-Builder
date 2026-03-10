import asyncio
from typing import List
from .models import ResumeData, JDAnalysis, MatchReport
from .bullet_rewriter import rewrite_all_bullets
from .ai_client import chat
import re

SUMMARY_PROMPT = """Rewrite this professional summary to better align with the job description.

JOB TITLE: {job_title}
KEY SKILLS SOUGHT: {key_skills}

ORIGINAL SUMMARY:
{summary}

Rules:
- Keep it truthful to the original — only reframe emphasis
- Naturally mention 2-3 of the most relevant skills from the JD
- Keep it to 3-4 sentences max
- Do NOT add fake experience or skills

Return ONLY the rewritten summary as plain text.
"""


def _prioritize_skills(skills: List[str], jd: JDAnalysis) -> List[str]:
    """Reorder skills list to put JD-matching skills first."""
    jd_all = set(s.lower() for s in jd.required_skills + jd.preferred_skills + jd.tools_technologies)
    priority, rest = [], []
    for skill in skills:
        if any(jd_term in skill.lower() or skill.lower() in jd_term for jd_term in jd_all):
            priority.append(skill)
        else:
            rest.append(skill)
    return priority + rest


def _score_experience(exp, jd: JDAnalysis) -> int:
    jd_terms = set(s.lower() for s in jd.required_skills + jd.tools_technologies + jd.ats_keywords)
    text = " ".join([exp.role, exp.company] + exp.bullets).lower()
    return sum(1 for term in jd_terms if term in text)


def _score_project(proj, jd: JDAnalysis) -> int:
    jd_terms = set(s.lower() for s in jd.required_skills + jd.tools_technologies + jd.ats_keywords)
    text = " ".join([proj.name] + proj.technologies + proj.bullets).lower()
    return sum(1 for term in jd_terms if term in text)


async def _rewrite_summary(summary: str, jd: JDAnalysis) -> str:
    if not summary:
        return summary
    key_skills = ", ".join((jd.required_skills + jd.tools_technologies)[:8])
    prompt = SUMMARY_PROMPT.format(
        job_title=jd.job_title,
        key_skills=key_skills,
        summary=summary,
    )
    return await chat(prompt, max_tokens=512)


async def optimize_resume(
    resume: ResumeData,
    jd: JDAnalysis,
    match_report: MatchReport,
    rewrite_bullets: bool = True,
) -> "tuple[ResumeData, List[str]]":
    """
    Optimize the resume for the given JD.
    Total AI calls: 3 (parse_jd + parse_resume already done upstream)
      - 1 for summary rewrite
      - 1 for ALL bullet rewrites (batched)
    Returns (optimized_resume, changes_summary).
    """
    changes: List[str] = []
    data = resume.model_dump()

    # 1. Reorder projects by relevance first (before bullet rewriting)
    reordered_projects = resume.projects
    if resume.projects:
        scored = sorted(enumerate(resume.projects), key=lambda x: _score_project(x[1], jd), reverse=True)
        reordered_projects = [p for _, p in scored]
        if [p.name for p in reordered_projects] != [p.name for p in resume.projects]:
            changes.append("Reordered projects to surface most JD-relevant work first")

    # 2. Batch rewrite ALL bullets (experiences + projects) in ONE AI call
    if rewrite_bullets and (resume.experience or reordered_projects):
        updated_exps, updated_projs = await rewrite_all_bullets(
            resume.experience, reordered_projects, jd
        )
        data["experience"] = [e.model_dump() for e in updated_exps]
        data["projects"] = [p.model_dump() for p in updated_projs]
        if resume.experience:
            changes.append(f"Rewrote bullet points for {len(resume.experience)} experience entries to highlight JD-relevant technologies")
    else:
        data["projects"] = [p.model_dump() for p in reordered_projects]

    # 3. Rewrite summary (sequential, after bullets)
    if resume.summary:
        new_summary = await _rewrite_summary(resume.summary, jd)
        if new_summary != resume.summary:
            data["summary"] = new_summary
            changes.append("Rewrote summary to emphasize JD-relevant experience")

    # 4. Prioritize skills
    original_skills = resume.skills[:]
    data["skills"] = _prioritize_skills(resume.skills, jd)
    if data["skills"] != original_skills:
        changes.append("Reordered skills to prioritize JD keywords")

    # 5. Note most relevant role
    if resume.experience:
        scores = [_score_experience(exp, jd) for exp in resume.experience]
        top_idx = scores.index(max(scores)) if scores else 0
        if top_idx > 0:
            changes.append(f"Most relevant role: '{resume.experience[top_idx].role}' at '{resume.experience[top_idx].company}'")

    # 6. Note missing skills
    if match_report.missing_skills:
        missing_top = match_report.missing_skills[:5]
        changes.append(f"Gap: {len(match_report.missing_skills)} JD skills not found — consider adding if applicable: {', '.join(missing_top)}")

    return ResumeData(**data), changes
