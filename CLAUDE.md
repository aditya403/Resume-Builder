# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Resume Builder — user uploads a PDF/DOCX → AI extracts structured JSON → JSON is filled into a fixed LaTeX template → user downloads `.tex` file.

## Running the App

```bash
# Backend
cd backend && source venv/bin/activate && uvicorn main:app --reload
# http://localhost:8000

# Frontend
cd frontend && npm run dev
# http://localhost:5173
```

## Architecture

```
resume-builder/
├── backend/
│   ├── main.py                        # FastAPI app + CORS
│   ├── requirements.txt
│   ├── .env                           # OPENROUTER_API_KEY
│   ├── models/resume.py               # Pydantic schemas
│   ├── services/
│   │   ├── document_handler.py        # PDF→pymupdf text, DOCX→mammoth markdown
│   │   └── ai_service.py              # parse_resume(), generate_latex()
│   └── routers/resume.py             # POST /api/parse-resume, POST /api/generate-latex
├── frontend/
│   └── src/
│       ├── App.tsx                    # 3-step state machine
│       ├── components/                # UploadStep, JsonStep, LatexStep, StepIndicator
│       ├── services/api.ts            # fetch wrappers
│       └── types/resume.ts            # TypeScript interfaces
└── templates/
    └── jakes_resume.tex               # Fixed LaTeX template (XeLaTeX)
```

## Key Conventions

### LaTeX Output — XeLaTeX ONLY
- The user compiles in **Overleaf with XeLaTeX compiler**
- Use `\usepackage{fontspec}` — do NOT use `\usepackage[utf8]{inputenc}` or `\usepackage[T1]{fontenc}`
- Do NOT include `\input{glyphtounicode}` or `\pdfgentounicode=1` (pdfLaTeX-only, breaks XeLaTeX)
- `\resumeSubheading` arg order: `{Company}{Location}{Title}{Date}`
- Summary section: plain `\small{...}` paragraph, not wrapped in `\resumeSubheading`

### AI / OpenRouter
- Uses OpenRouter API (free tier) — key stored in `backend/.env` as `OPENROUTER_API_KEY`
- Model fallback list in `ai_service.py` cycles through 5 free models on rate-limit
- Unicode normalization (`_normalize_for_latex`) runs before sending data to the model
- No system messages — Gemma models don't support them; instructions go in user message

### Frontend
- Vite proxies `/api/*` → `http://localhost:8000`
- Step 3 (LatexStep) streams the response and auto-scrolls

## Build Commands

```bash
# Backend
pip install -r requirements.txt

# Frontend
npm install
npm run build   # production build
npm run dev     # dev server
```
