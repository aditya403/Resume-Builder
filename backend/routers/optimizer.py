import sys
import os
import json
import io

# Add project root to path so resume_optimizer is importable
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from fastapi import APIRouter, UploadFile, File, Form
from fastapi.responses import StreamingResponse

from resume_optimizer.jd_parser import parse_jd
from resume_optimizer.resume_parser import parse_resume
from resume_optimizer.skill_matcher import match_skills
from resume_optimizer.optimizer import optimize_resume
from resume_optimizer.output_generator import to_latex
from services.document_handler import process_docx

router = APIRouter(prefix="/api")


async def _run_optimization(jd_text: str, file_bytes: bytes, filename: str):
    """Async generator yielding NDJSON progress lines then a final result line."""

    def status(msg: str) -> str:
        return json.dumps({"type": "status", "message": msg}) + "\n"

    try:
        yield status("Parsing job description...")
        jd = await parse_jd(jd_text)
        yield status(f"JD parsed — {len(jd.required_skills)} required skills, {len(jd.tools_technologies)} tools identified")

        yield status("Parsing resume...")
        fname = filename.lower()
        if fname.endswith(".docx"):
            markdown = await process_docx(file_bytes)
            resume = await parse_resume(markdown)
        elif fname.endswith(".pdf"):
            import fitz
            doc = fitz.open(stream=io.BytesIO(file_bytes), filetype="pdf")
            text = "\n".join(page.get_text() for page in doc)
            resume = await parse_resume(text)
        else:
            resume = await parse_resume(file_bytes.decode("utf-8", errors="replace"))
        yield status(f"Resume parsed — {len(resume.experience)} jobs, {len(resume.skills)} skills found")

        yield status("Running semantic skill matching...")
        match_report = match_skills(jd, resume)
        yield status(
            f"Match complete — {match_report.coverage_percentage}% coverage, "
            f"{len(match_report.strong_matches)} strong, "
            f"{len(match_report.missing_skills)} missing"
        )

        yield status("Rewriting bullets and optimizing resume for ATS...")
        optimized, changes = await optimize_resume(resume, jd, match_report, rewrite_bullets=True)
        yield status(f"Optimization done — {len(changes)} improvements applied")

        yield status("Generating XeLaTeX output...")
        latex = to_latex(optimized)

        yield json.dumps({
            "type": "result",
            "latex": latex,
            "coverage": match_report.coverage_percentage,
            "overall_score": match_report.overall_score,
            "strong_matches": [m.skill for m in match_report.strong_matches],
            "weak_matches": [m.skill for m in match_report.weak_matches],
            "missing_skills": match_report.missing_skills,
            "changes": changes,
        }) + "\n"

    except Exception as e:
        yield json.dumps({"type": "error", "message": str(e)}) + "\n"


@router.post("/optimize-resume")
async def optimize_resume_endpoint(
    jd_text: str = Form(...),
    file: UploadFile = File(...),
):
    file_bytes = await file.read()
    filename = file.filename or "resume.txt"

    return StreamingResponse(
        _run_optimization(jd_text, file_bytes, filename),
        media_type="application/x-ndjson",
    )
