import base64
import mammoth

async def process_pdf(file_bytes: bytes) -> tuple[str, str]:
    """Returns (base64_data, media_type) for PDF files."""
    b64 = base64.standard_b64encode(file_bytes).decode("utf-8")
    return b64, "application/pdf"

async def process_docx(file_bytes: bytes) -> str:
    """Converts DOCX to markdown using mammoth."""
    import io
    result = mammoth.convert_to_markdown(io.BytesIO(file_bytes))
    return result.value
