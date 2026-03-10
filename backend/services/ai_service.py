import asyncio
import json
import os
from pathlib import Path
from openai import AsyncOpenAI, RateLimitError, APIStatusError
from dotenv import load_dotenv

load_dotenv()

client = AsyncOpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1",
)

MODELS = [
    "google/gemini-2.0-flash-001",
    "openai/gpt-4o-mini",
]

SCHEMA_DESCRIPTION = """
{
  "personal_information": {
    "name": "string",
    "email": "string",
    "phone": "string",
    "location": "string",
    "linkedin": "string (URL or username)",
    "github": "string (URL or username)",
    "website": "string (URL)"
  },
  "summary": "string (professional summary/objective)",
  "skills": {
    "category_name": ["skill1", "skill2", ...]
  },
  "work_experience": [
    {
      "company": "string",
      "title": "string",
      "location": "string",
      "start_date": "string (e.g. Jan 2020)",
      "end_date": "string (e.g. Dec 2022 or Present)",
      "description": ["bullet point 1", "bullet point 2", ...]
    }
  ],
  "education": [
    {
      "institution": "string",
      "degree": "string (e.g. Bachelor of Science)",
      "field": "string (e.g. Computer Science)",
      "start_date": "string",
      "end_date": "string",
      "gpa": "string (optional)",
      "highlights": ["string", ...]
    }
  ],
  "projects": [
    {
      "name": "string",
      "description": "string",
      "technologies": ["tech1", "tech2", ...],
      "url": "string (optional)",
      "highlights": ["bullet point 1", ...]
    }
  ],
  "certifications": [
    {
      "name": "string",
      "issuer": "string",
      "date": "string"
    }
  ],
  "achievements": ["string", ...]
}
"""

def _extract_pdf_text(file_bytes: bytes) -> str:
    """Extract plain text from PDF bytes using pymupdf."""
    import fitz  # pymupdf
    import io
    doc = fitz.open(stream=io.BytesIO(file_bytes), filetype="pdf")
    return "\n".join(page.get_text() for page in doc)


async def parse_resume(file_bytes: bytes, mime_type: str, markdown_text: str = None) -> dict:
    """Parse resume from PDF or DOCX and return structured JSON. Tries multiple models."""

    if markdown_text:
        resume_text = f"Resume content (converted from DOCX to Markdown):\n\n{markdown_text}"
    else:
        resume_text = f"Resume content (extracted from PDF):\n\n{_extract_pdf_text(file_bytes)}"

    user_message = f"You are an expert resume parser. Extract all information from the resume below and return ONLY valid JSON matching the provided schema. No markdown, no code blocks, no explanation - just raw JSON.\n\n{resume_text}\n\nExtract all resume data as JSON matching this schema:\n{SCHEMA_DESCRIPTION}\n\nReturn ONLY valid JSON, no other text, no markdown code blocks."

    last_error = None
    for model in MODELS:
        try:
            response = await client.chat.completions.create(
                model=model,
                max_tokens=4096,
                messages=[{"role": "user", "content": user_message}]
            )
            text_content = response.choices[0].message.content.strip()
            if text_content.startswith("```"):
                lines = text_content.split("\n")
                text_content = "\n".join(lines[1:-1])
            return json.loads(text_content)
        except (RateLimitError, APIStatusError) as e:
            last_error = e
            await asyncio.sleep(2)
            continue

    raise last_error


def _normalize_for_latex(data: dict) -> dict:
    """Replace problematic Unicode characters with ASCII/LaTeX equivalents."""
    replacements = {
        '\u2011': '-',   # non-breaking hyphen → regular hyphen
        '\u2012': '--',  # figure dash
        '\u2013': '--',  # en dash
        '\u2014': '---', # em dash
        '\u00b7': r'$\cdot$',  # middle dot → LaTeX math dot
        '\u2019': "'",   # right single quotation mark
        '\u2018': "'",   # left single quotation mark
        '\u201c': '``',  # left double quotation mark
        '\u201d': "''",  # right double quotation mark
        '\u00a0': ' ',   # non-breaking space
        '\u2022': r'\textbullet{}', # bullet
    }
    text = json.dumps(data)
    for char, replacement in replacements.items():
        text = text.replace(char, replacement)
    return json.loads(text)


async def generate_latex(resume_data: dict):
    """Generate LaTeX from resume data using the fixed template. Yields text chunks."""
    template_path = Path(__file__).parent.parent.parent / "templates" / "jakes_resume.tex"
    template = template_path.read_text()

    clean_data = _normalize_for_latex(resume_data)

    prompt = f"""You have a LaTeX resume template and resume data in JSON format.
Fill in the template with the resume data.

TEMPLATE:
{template}

RESUME DATA (JSON):
{json.dumps(clean_data, indent=2, ensure_ascii=False)}

Instructions:
- Replace all placeholder content in the template with the actual resume data
- Keep the LaTeX structure and formatting commands intact
- If a section has no data (empty list or None), comment it out or remove it gracefully
- Properly escape any special LaTeX characters in the data (& % $ # _ {{}} ~ ^ \\)
- The \\resumeSubheading command takes 4 args: {{Company}}{{Location}}{{Job Title}}{{Date Range}}
- For the Summary section, render it as a plain \\small paragraph directly inside the section — do NOT wrap it in \\resumeSubHeadingListStart or \\resumeSubheading
- Do NOT include any characters outside ASCII or standard LaTeX math mode — use $\\cdot$ for bullet separators in headers
- The document uses XeLaTeX — do NOT include \\input{{glyphtounicode}}, \\pdfgentounicode, \\usepackage[utf8]{{inputenc}}, or \\usepackage[T1]{{fontenc}}
- Return ONLY the complete LaTeX document, no explanation, no markdown code blocks"""

    last_error = None
    for model in MODELS:
        try:
            stream = await client.chat.completions.create(
                model=model,
                max_tokens=8192,
                stream=True,
                messages=[{"role": "user", "content": prompt}]
            )
            async for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
            return
        except (RateLimitError, APIStatusError) as e:
            last_error = e
            await asyncio.sleep(2)
            continue

    raise last_error
