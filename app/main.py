from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .core import generate_sop, generate_document
from .config import settings
from .export import text_to_pdf, text_to_word

app = FastAPI(title="Micro-Consultant", description="AI SOP Generator for Small Businesses")

templates = Jinja2Templates(directory="app/templates")


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Landing page with app description."""
    return templates.TemplateResponse("home.html", {"request": request})


@app.get("/app", response_class=HTMLResponse)
async def read_root(request: Request, type: str = None):
    """Main application page."""
    # Map query parameter to document type, default to "sop"
    document_type = type if type in ["sop", "handbook", "training", "policy", "plan"] else "sop"
    
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "result": None,
            "error": None,
            "business_description": "",
            "document_type": document_type,
            "doc_subtype": "general",
            "tone": "professional",
            "length": "standard",
            "include_examples": "off",
        },
    )


@app.get("/health")
async def health_check():
    """Health check endpoint for monitoring."""
    return {"status": "healthy", "service": "micro-consultant"}


@app.post("/generate", response_class=HTMLResponse)
async def generate(
    request: Request,
    business_description: str = Form(...),
    document_type: str = Form("sop"),
    doc_subtype: str = Form("general"),
    tone: str = Form("professional"),
    length: str = Form("standard"),
    include_examples: str = Form("off"),
):
    if not business_description.strip():
        return templates.TemplateResponse(
            "index.html",
            {
                "request": request,
                "result": None,
                "error": "Please enter a short description of your business.",
                "business_description": business_description,
                "document_type": document_type,
                "doc_subtype": doc_subtype,
                "tone": tone,
                "length": length,
                "include_examples": include_examples,
            },
        )

    try:
        result = generate_document(
            business_description, 
            document_type=document_type, 
            doc_subtype=doc_subtype,
            tone=tone,
            length=length,
            include_examples=(include_examples == "on")
        )
    except Exception as e:
        # Log the error for debugging but show user-friendly message
        error_msg = (
            "An error occurred while generating your document. "
            "Please ensure Ollama is running and the model is installed, then try again."
        )
        return templates.TemplateResponse(
            "index.html",
            {
                "request": request,
                "result": None,
                "error": error_msg,
                "business_description": business_description,
                "document_type": document_type,
                "doc_subtype": doc_subtype,
                "tone": tone,
                "length": length,
                "include_examples": include_examples,
            },
        )

    # If the result looks like an error message from safety or index issues,
    # show it as an error in the UI rather than as an SOP.
    if result.startswith("Your input is too long") or result.startswith(
        "I detected an attempt"
    ) or result.startswith("The knowledge index is not built yet"):
        return templates.TemplateResponse(
            "index.html",
            {
                "request": request,
                "result": None,
                "error": result,
                "business_description": business_description,
                "document_type": document_type,
                "doc_subtype": doc_subtype,
                "tone": tone,
                "length": length,
                "include_examples": include_examples,
            },
        )

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "result": result,
            "error": None,
            "business_description": business_description,
            "document_type": document_type,
            "doc_subtype": doc_subtype,
        },
    )


@app.post("/download/{format}")
async def download_document(
    format: str,
    content: str = Form(...),
    document_type: str = Form("sop"),
):
    """Download document in specified format (pdf, docx, txt)."""
    doc_type_names = {
        "sop": "SOP",
        "handbook": "Employee_Handbook",
        "training": "Training_Manual",
        "policy": "Policy_Document",
        "plan": "Business_Plan",
    }
    
    from datetime import datetime
    date_str = datetime.now().strftime("%Y-%m-%d")
    base_name = doc_type_names.get(document_type, "Document")
    
    if format == "pdf":
        pdf_buffer = text_to_pdf(content)
        return Response(
            content=pdf_buffer.getvalue(),
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'attachment; filename="{base_name}_{date_str}.pdf"'
            }
        )
    elif format == "docx":
        docx_buffer = text_to_word(content)
        return Response(
            content=docx_buffer.getvalue(),
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            headers={
                "Content-Disposition": f'attachment; filename="{base_name}_{date_str}.docx"'
            }
        )
    elif format == "txt":
        return Response(
            content=content,
            media_type="text/plain",
            headers={
                "Content-Disposition": f'attachment; filename="{base_name}_{date_str}.txt"'
            }
        )
    else:
        raise HTTPException(status_code=400, detail="Invalid format. Use pdf, docx, or txt.")
