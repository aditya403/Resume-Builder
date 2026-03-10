# Resume Builder

An AI-powered resume builder that parses your existing resume (PDF or DOCX), extracts structured data, and generates a clean LaTeX file using Jake's Resume template — ready to compile on Overleaf.

## Features

- Upload a PDF or DOCX resume
- AI extracts structured JSON (work experience, education, skills, projects, etc.)
- Edit the extracted JSON directly in the browser
- Generate a polished `.tex` file using Jake's Resume template (XeLaTeX-compatible)
- Download and compile on Overleaf with zero setup

## Tech Stack

**Backend**
- [FastAPI](https://fastapi.tiangolo.com/) — REST API + streaming responses
- [PyMuPDF](https://pymupdf.readthedocs.io/) — PDF text extraction
- [Mammoth](https://github.com/mwilliamson/python-mammoth) — DOCX → Markdown
- [OpenRouter](https://openrouter.ai/) — Free-tier LLM API (Gemma, Mistral, etc.)

**Frontend**
- [React](https://react.dev/) + [TypeScript](https://www.typescriptlang.org/)
- [Vite](https://vitejs.dev/) — dev server + build tool
- [Tailwind CSS](https://tailwindcss.com/) — styling

**LaTeX**
- Jake's Resume template — compiled with **XeLaTeX** (Overleaf)

## Project Structure

```
resume-builder/
├── backend/
│   ├── main.py                  # FastAPI app + CORS
│   ├── requirements.txt
│   ├── .env                     # OPENROUTER_API_KEY (not committed)
│   ├── models/resume.py         # Pydantic schemas
│   ├── services/
│   │   ├── document_handler.py  # PDF/DOCX text extraction
│   │   └── ai_service.py        # parse_resume(), generate_latex()
│   └── routers/resume.py        # API routes
├── frontend/
│   └── src/
│       ├── App.tsx              # 3-step state machine
│       ├── components/          # UploadStep, JsonStep, LatexStep, StepIndicator
│       ├── services/api.ts      # fetch wrappers
│       └── types/resume.ts      # TypeScript interfaces
└── templates/
    └── jakes_resume.tex         # XeLaTeX template
```

## Getting Started

### Prerequisites

- Python 3.10+
- Node.js 18+
- An [OpenRouter](https://openrouter.ai/) API key (free tier works)

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file in the `backend/` directory:

```env
OPENROUTER_API_KEY=your_api_key_here
```

Start the server:

```bash
uvicorn main:app --reload
# Running at http://localhost:8000
```

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
# Running at http://localhost:5173
```

The Vite dev server proxies `/api/*` requests to `http://localhost:8000` automatically.

## Usage

1. Open `http://localhost:5173` in your browser
2. **Step 1 — Upload**: Drop in your resume (PDF or DOCX)
3. **Step 2 — Review JSON**: The AI parses your resume into structured JSON. Edit any fields as needed.
4. **Step 3 — Generate LaTeX**: Click generate to get a `.tex` file. Copy it into Overleaf, set the compiler to **XeLaTeX**, and compile.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/parse-resume` | Upload PDF/DOCX → returns structured JSON |
| POST | `/api/generate-latex` | JSON → streams LaTeX output |

## LaTeX / Overleaf Notes

- The template uses `\usepackage{fontspec}` — requires **XeLaTeX** compiler
- In Overleaf: **Menu → Compiler → XeLaTeX**
- Do not use `inputenc`, `fontenc`, or `glyphtounicode` (pdfLaTeX-only packages)

## AI Model

The app uses OpenRouter's free-tier models with a fallback chain. If one model hits a rate limit, it automatically retries with the next. Current fallback list is configured in `backend/services/ai_service.py`.

## License

MIT
