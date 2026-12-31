
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
from contextlib import contextmanager
from botocore.exceptions import ClientError

from services.pdf_service import extract_text
from services.chunk_service import split_pages
from services.s3_vector_service import store_chunks, search_chunks
from services.rag_service import answer_question
from services.s3_service import upload_pdf, download_pdf

import tempfile
import uuid

from pydantic import BaseModel, Field


class SearchRequest(BaseModel):
    query: str


class AskRequest(BaseModel):
    question: str = Field(
        min_length=1,
        max_length=2000
    )


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173",
                   "https://main.d309c0omcxeekq.amplifyapp.com"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB


# Helper functions

@contextmanager
def document_file(document_id):

    try:
        temp_path = Path(download_pdf(document_id))

    except ClientError as error:
        error_code = error.response.get("Error", {}).get("Code")

        if error_code in ("NoSuchKey", "404", "NotFound"):
            raise HTTPException(
                status_code=404,
                detail="Document not found."
            )

        print("S3 download error:", error)

        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve document from storage."
        )

    try:
        yield temp_path

    finally:
        temp_path.unlink(missing_ok=True)


# API methods

@app.get("/")
def home():
    return {"message": "PDF Parser API is running!"}


@app.post("/api/upload")
async def upload_pdf_endpoint(file: UploadFile = File(...)):

    # Check file extension
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed."
        )

    # Check PDF signature
    signature = await file.read(5)
    await file.seek(0)

    if signature != b"%PDF-":
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file."
        )

    document_id = str(uuid.uuid4())
    file_size = 0
    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=".pdf",
            delete=False
        ) as buffer:

            temp_path = Path(buffer.name)

            while chunk := await file.read(1024 * 1024):
                file_size += len(chunk)

                if file_size > MAX_FILE_SIZE:
                    raise HTTPException(
                        status_code=413,
                        detail="File is too large. Maximum size is 20 MB."
                    )

                buffer.write(chunk)

        # Upload PDF to S3
        upload_pdf(temp_path, document_id)

    except HTTPException:
        raise

    except Exception as error:
        print("PDF upload error:", error)

        raise HTTPException(
            status_code=500,
            detail="Failed to upload PDF."
        )

    finally:
        if temp_path and temp_path.exists():
            temp_path.unlink(missing_ok=True)

    return {
        "message": "PDF uploaded successfully!",
        "document_id": document_id,
        "filename": file.filename,
        "size": file_size,
        "duplicate": False
    }


@app.get("/api/documents/{document_id}/text")
def get_document_text(document_id: str):

    with document_file(document_id) as file_path:
        pages = extract_text(file_path)

    return {
        "document_id": document_id,
        "total_pages": len(pages),
        "pages": pages
    }


@app.get("/api/documents/{document_id}/chunks")
def get_document_chunks(document_id: str):

    with document_file(document_id) as file_path:
        pages = extract_text(file_path)
        chunks = split_pages(pages)

    return {
        "document_id": document_id,
        "total_chunks": len(chunks),
        "chunks": chunks
    }


@app.post("/api/documents/{document_id}/index")
def index_document(document_id: str):

    with document_file(document_id) as file_path:
        pages = extract_text(file_path)
        chunks = split_pages(pages)

    total_stored = store_chunks(
        document_id,
        chunks
    )

    return {
        "message": "Document indexed successfully!",
        "document_id": document_id,
        "total_chunks_stored": total_stored
    }


@app.post("/api/documents/{document_id}/search")
def search_document(document_id: str, request: SearchRequest):

    results = search_chunks(
        document_id=document_id,
        query=request.query,
        n_results=5
    )

    return {
        "document_id": document_id,
        "query": request.query,
        "results": results
    }



@app.post("/api/documents/{document_id}/ask")
def ask_document(document_id: str, request: AskRequest):

    try:
        return answer_question(
            document_id=document_id,
            question=request.question
        )

    except HTTPException:
        raise

    except Exception as error:
        print("Question processing error:", error)

        raise HTTPException(
            status_code=500,
            detail="An error occurred while processing your question."
        )

