"""
Resume Optimizer CLI

Usage:
  python -m resume_optimizer.main --jd job_description.txt --resume resume.tex --format latex
  python -m resume_optimizer.main --jd job_description.txt --resume resume.pdf --format markdown
  python -m resume_optimizer.main --jd job_description.txt --resume resume.txt --no-rewrite
"""

import argparse
import asyncio
import sys
from pathlib import Path
from typing import Optional

from .jd_parser import parse_jd
from .resume_parser import parse_resume
from .skill_matcher import match_skills
from .optimizer import optimize_resume
from .output_generator import to_latex, to_markdown, to_plain_text, generate_report
from .models import OptimizationResult


async def run(jd_text: str, resume_text: str, output_format: str, rewrite_bullets: bool, output_path: Optional[str]):
    print("🔍 Parsing job description...")
    jd = await parse_jd(jd_text)
    print(f"   Role: {jd.job_title} | Required skills: {len(jd.required_skills)} | Tools: {len(jd.tools_technologies)}")

    print("📄 Parsing resume...")
    resume = await parse_resume(resume_text)
    print(f"   Found: {len(resume.experience)} jobs, {len(resume.projects)} projects, {len(resume.skills)} skills")

    print("🔗 Matching skills...")
    match_report = match_skills(jd, resume)
    print(f"   Coverage: {match_report.coverage_percentage}% | Strong: {len(match_report.strong_matches)} | Missing: {len(match_report.missing_skills)}")

    print("✨ Optimizing resume...")
    if not rewrite_bullets:
        print("   (bullet rewriting skipped)")
    optimized, changes = await optimize_resume(resume, jd, match_report, rewrite_bullets=rewrite_bullets)
    print(f"   {len(changes)} changes made")

    result = OptimizationResult(
        original_resume=resume,
        optimized_resume=optimized,
        jd_analysis=jd,
        match_report=match_report,
        changes_summary=changes,
    )

    # Generate output
    if output_format == "latex":
        output = to_latex(optimized)
        ext = ".tex"
    elif output_format == "markdown":
        output = to_markdown(optimized)
        ext = ".md"
    else:
        output = to_plain_text(optimized)
        ext = ".txt"

    report = generate_report(result)

    # Print report to stdout
    print("\n" + report)

    # Write output file
    if output_path:
        out = Path(output_path)
    else:
        out = Path(f"optimized_resume{ext}")

    out.write_text(output, encoding="utf-8")
    print(f"✅ Optimized resume saved to: {out.resolve()}")

    return result


def main():
    parser = argparse.ArgumentParser(description="Tailor a resume to a job description")
    parser.add_argument("--jd", required=True, help="Path to job description text file")
    parser.add_argument("--resume", required=True, help="Path to resume file (txt/md/tex)")
    parser.add_argument("--format", choices=["latex", "markdown", "text"], default="latex",
                        help="Output format (default: latex)")
    parser.add_argument("--output", help="Output file path (default: optimized_resume.[ext])")
    parser.add_argument("--no-rewrite", action="store_true",
                        help="Skip AI bullet rewriting (faster, structural changes only)")
    args = parser.parse_args()

    jd_text = Path(args.jd).read_text(encoding="utf-8")
    resume_text = Path(args.resume).read_text(encoding="utf-8")

    asyncio.run(run(jd_text, resume_text, args.format, not args.no_rewrite, args.output))


if __name__ == "__main__":
    main()
