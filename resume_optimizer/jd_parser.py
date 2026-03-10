import json
import re
from .models import JDAnalysis
from .ai_client import chat

PROMPT_TEMPLATE = """Analyze this job description and extract structured information.

JOB DESCRIPTION:
{jd_text}

Return ONLY a valid JSON object with this exact structure (no markdown, no explanation):
{{
  "job_title": "string",
  "industry": "string",
  "required_skills": ["skill1", "skill2"],
  "preferred_skills": ["skill1", "skill2"],
  "tools_technologies": ["tool1", "tool2"],
  "responsibilities": ["responsibility1", "responsibility2"],
  "ats_keywords": ["keyword1", "keyword2"]
}}

Rules:
- required_skills: explicitly stated as required/must-have
- preferred_skills: stated as nice-to-have/preferred/bonus
- tools_technologies: specific software, frameworks, platforms mentioned
- ats_keywords: important terms an ATS would scan for (include job title, domain terms)
- Keep lists concise and non-redundant
"""


async def parse_jd(jd_text: str) -> JDAnalysis:
    """Parse a job description into structured JDAnalysis."""
    response = await chat(PROMPT_TEMPLATE.format(jd_text=jd_text))

    # Strip markdown code fences if present
    text = response.strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-z]*\n?", "", text)
        text = re.sub(r"\n?```$", "", text)

    data = json.loads(text)
    return JDAnalysis(**data)
