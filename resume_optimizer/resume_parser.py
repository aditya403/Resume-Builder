import json
import re
from .models import ResumeData
from .ai_client import chat


def detect_format(text: str) -> str:
    """Detect if resume is latex, markdown, or plain text."""
    if "\\documentclass" in text or "\\begin{document}" in text:
        return "latex"
    if re.search(r"^#{1,3}\s+\w+", text, re.MULTILINE):
        return "markdown"
    return "plain"


def strip_latex(text: str) -> str:
    """Convert LaTeX to readable plain text for AI processing."""
    # Remove comments
    text = re.sub(r"%.*$", "", text, flags=re.MULTILINE)
    # Remove common resume commands but keep their arguments
    text = re.sub(r"\\resumeItem\{([^}]*)\}", r"• \1", text)
    text = re.sub(r"\\resumeSubheading\{([^}]*)\}\{([^}]*)\}\{([^}]*)\}\{([^}]*)\}", r"\1 | \3 | \2 | \4", text)
    text = re.sub(r"\\resumeProjectHeading\{([^}]*)\}\{([^}]*)\}", r"\1 | \2", text)
    text = re.sub(r"\\textbf\{([^}]*)\}", r"\1", text)
    text = re.sub(r"\\textit\{([^}]*)\}", r"\1", text)
    text = re.sub(r"\\href\{[^}]*\}\{([^}]*)\}", r"\1", text)
    text = re.sub(r"\\underline\{([^}]*)\}", r"\1", text)
    text = re.sub(r"\\section\{([^}]*)\}", r"\n\n=== \1 ===\n", text)
    # Remove remaining LaTeX commands
    text = re.sub(r"\\[a-zA-Z]+\*?\{[^}]*\}", "", text)
    text = re.sub(r"\\[a-zA-Z]+\*?", "", text)
    text = re.sub(r"\{|\}", "", text)
    # Clean up whitespace
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


PROMPT_TEMPLATE = """Parse this resume into structured JSON.

RESUME:
{resume_text}

Return ONLY a valid JSON object with this exact structure (no markdown, no explanation):
{{
  "name": "string",
  "email": "string or null",
  "phone": "string or null",
  "location": "string or null",
  "linkedin": "string or null",
  "github": "string or null",
  "summary": "string",
  "skills": ["skill1", "skill2"],
  "experience": [
    {{
      "company": "string",
      "role": "string",
      "duration": "string",
      "location": "string or null",
      "bullets": ["bullet1", "bullet2"]
    }}
  ],
  "projects": [
    {{
      "name": "string",
      "description": "string or null",
      "technologies": ["tech1"],
      "bullets": ["bullet1"]
    }}
  ],
  "education": [
    {{
      "institution": "string",
      "degree": "string",
      "field": "string or null",
      "duration": "string"
    }}
  ],
  "certifications": ["cert1"],
  "achievements": ["achievement1"]
}}
"""


async def parse_resume(raw_text: str) -> ResumeData:
    """Parse resume from any format into structured ResumeData."""
    fmt = detect_format(raw_text)

    if fmt == "latex":
        processed = strip_latex(raw_text)
    else:
        processed = raw_text

    response = await chat(PROMPT_TEMPLATE.format(resume_text=processed))

    text = response.strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-z]*\n?", "", text)
        text = re.sub(r"\n?```$", "", text)

    data = json.loads(text)
    return ResumeData(**data)
