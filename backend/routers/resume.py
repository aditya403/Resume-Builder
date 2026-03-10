from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse
from openai import RateLimitError, APIStatusError
from models.resume import GenerateLatexRequest
from services.document_handler import process_docx
from services.ai_service import parse_resume, generate_latex

router = APIRouter(prefix="/api")

ALLOWED_TYPES = {
    "application/pdf": "pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": "docx",
}

@router.post("/parse-resume")
async def parse_resume_endpoint(file: UploadFile = File(...)):
    content_type = file.content_type or ""

    filename = file.filename or ""
    if content_type not in ALLOWED_TYPES:
        if filename.endswith(".pdf"):
            content_type = "application/pdf"
        elif filename.endswith(".docx"):
            content_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        else:
            raise HTTPException(status_code=400, detail="Only PDF and DOCX files are supported")

    file_bytes = await file.read()

    try:
        if ALLOWED_TYPES[content_type] == "pdf":
            resume_json = await parse_resume(file_bytes, content_type)
        else:
            markdown_text = await process_docx(file_bytes)
            resume_json = await parse_resume(file_bytes, content_type, markdown_text=markdown_text)

        return {"data": resume_json}
    except RateLimitError as e:
        raise HTTPException(status_code=429, detail="AI model is rate-limited. Please wait a moment and try again.")
    except APIStatusError as e:
        raise HTTPException(status_code=502, detail=f"AI provider error: {e.message}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/generate-latex")
async def generate_latex_endpoint(request: GenerateLatexRequest):
    async def stream_latex():
        try:
            async for chunk in generate_latex(request.resume_data):
                yield chunk
        except RateLimitError:
            yield "\n\n% ERROR: AI model is rate-limited. Please wait a moment and try again."
        except APIStatusError as e:
            yield f"\n\n% ERROR: AI provider error: {e.message}"
        except Exception as e:
            yield f"\n\n% ERROR: {str(e)}"

    return StreamingResponse(
        stream_latex(),
        media_type="text/plain",
        headers={"Content-Disposition": "attachment; filename=resume.tex"}
    )
