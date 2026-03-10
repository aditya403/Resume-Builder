from typing import List, Tuple
from .models import JDAnalysis, ResumeData, MatchReport, SkillMatch, MatchStrength

SIMILARITY_THRESHOLD_STRONG = 0.75
SIMILARITY_THRESHOLD_WEAK = 0.45


def _get_embedder():
    """Lazy-load sentence transformer. Falls back to None if not installed."""
    try:
        from sentence_transformers import SentenceTransformer
        import torch
        model = SentenceTransformer("all-MiniLM-L6-v2")
        return model
    except ImportError:
        return None


def _simple_similarity(a: str, b: str) -> float:
    """Token overlap similarity fallback when sentence-transformers unavailable."""
    a_tokens = set(a.lower().split())
    b_tokens = set(b.lower().split())
    if not a_tokens or not b_tokens:
        return 0.0
    intersection = a_tokens & b_tokens
    return len(intersection) / max(len(a_tokens), len(b_tokens))


def _cosine_similarities(model, queries: List[str], corpus: List[str]) -> List[List[float]]:
    """Compute cosine similarity matrix between queries and corpus."""
    import torch
    q_emb = model.encode(queries, convert_to_tensor=True)
    c_emb = model.encode(corpus, convert_to_tensor=True)
    scores = torch.nn.functional.cosine_similarity(
        q_emb.unsqueeze(1), c_emb.unsqueeze(0), dim=2
    )
    return scores.tolist()


def match_skills(jd: JDAnalysis, resume: ResumeData) -> MatchReport:
    """Compare JD skills against resume skills and experience."""
    # Gather all JD skills to match
    jd_skills = list(set(jd.required_skills + jd.preferred_skills + jd.tools_technologies))

    # Gather all resume skill signals: explicit skills + experience bullets + project techs
    resume_skill_pool: List[str] = list(resume.skills)
    for exp in resume.experience:
        resume_skill_pool.extend(exp.bullets)
    for proj in resume.projects:
        resume_skill_pool.extend(proj.technologies)
        resume_skill_pool.extend(proj.bullets)

    if not jd_skills or not resume_skill_pool:
        return MatchReport()

    embedder = _get_embedder()

    strong_matches: List[SkillMatch] = []
    weak_matches: List[SkillMatch] = []
    missing: List[str] = []

    if embedder:
        scores_matrix = _cosine_similarities(embedder, jd_skills, resume_skill_pool)
        for i, jd_skill in enumerate(jd_skills):
            row = scores_matrix[i]
            best_score = max(row)
            best_idx = row.index(best_score)
            matched_to = resume_skill_pool[best_idx]

            if best_score >= SIMILARITY_THRESHOLD_STRONG:
                strong_matches.append(SkillMatch(
                    skill=jd_skill,
                    match_strength=MatchStrength.STRONG,
                    score=round(best_score, 3),
                    matched_to=matched_to,
                ))
            elif best_score >= SIMILARITY_THRESHOLD_WEAK:
                weak_matches.append(SkillMatch(
                    skill=jd_skill,
                    match_strength=MatchStrength.WEAK,
                    score=round(best_score, 3),
                    matched_to=matched_to,
                ))
            else:
                missing.append(jd_skill)
    else:
        # Fallback: token overlap
        for jd_skill in jd_skills:
            best_score = 0.0
            best_match = ""
            for rs in resume_skill_pool:
                s = _simple_similarity(jd_skill, rs)
                if s > best_score:
                    best_score = s
                    best_match = rs

            if best_score >= SIMILARITY_THRESHOLD_STRONG:
                strong_matches.append(SkillMatch(
                    skill=jd_skill,
                    match_strength=MatchStrength.STRONG,
                    score=round(best_score, 3),
                    matched_to=best_match,
                ))
            elif best_score >= SIMILARITY_THRESHOLD_WEAK:
                weak_matches.append(SkillMatch(
                    skill=jd_skill,
                    match_strength=MatchStrength.WEAK,
                    score=round(best_score, 3),
                    matched_to=best_match,
                ))
            else:
                missing.append(jd_skill)

    total = len(jd_skills)
    matched = len(strong_matches) + len(weak_matches)
    coverage = round((matched / total) * 100, 1) if total > 0 else 0.0
    overall = round((sum(m.score for m in strong_matches) + sum(m.score * 0.5 for m in weak_matches)) / total, 3) if total > 0 else 0.0

    return MatchReport(
        strong_matches=strong_matches,
        weak_matches=weak_matches,
        missing_skills=missing,
        overall_score=overall,
        coverage_percentage=coverage,
    )
