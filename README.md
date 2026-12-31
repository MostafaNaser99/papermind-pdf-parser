# PaperMind - PDF RAG Assistant

**Ask questions about your PDF documents and get AI-generated answers grounded in the document's content.**

PaperMind is a full-stack Retrieval-Augmented Generation (RAG) application that allows users to upload PDF documents, index their content, and ask natural-language questions. Answers are generated using retrieved document passages and include page-level source citations.

## Screenshots

### Application interface
![PaperMind interface](docs/screenshots/interface.png)

### Document upload and indexing
![PDF upload](docs/screenshots/udpload.png)

### AI-generated answer with source citations
![Answer and citations](docs/screenshots/answer.png)

## Features

- PDF upload and text extraction.
- Automatic text chunking with overlapping sections.
- Semantic search using Gemini embeddings.
- Context-aware question answering using Gemini.
- Source citations linked to the original PDF pages.
- Cloud-based document and vector storage.

## Architecture

PaperMind uses a serverless AWS backend with a React frontend.

| Component | Technology |
|---|---|
| Frontend | React, Vite |
| Backend API | Python, FastAPI |
| PDF processing | PyMuPDF |
| Text chunking | LangChain Text Splitters |
| Embeddings | Gemini Embedding API |
| Answer generation | Gemini 3.5 Flash Lite |
| Vector storage | Amazon S3 |
| Backend hosting | AWS Lambda |
| API | Amazon API Gateway |
| Secrets management | AWS Systems Manager Parameter Store |
| Frontend hosting | AWS Amplify |

## How it works

1. **Upload:** The user uploads a PDF document.
2. **Extraction:** PyMuPDF extracts text from each page.
3. **Chunking:** The extracted text is divided into smaller overlapping chunks while retaining page numbers.
4. **Embedding:** Gemini generates vector embeddings for each chunk.
5. **Storage:** Document chunks and their embeddings are stored in Amazon S3.
6. **Retrieval:** When a question is submitted, its embedding is compared against stored document embeddings using cosine similarity.
7. **Generation:** The most relevant chunks are passed to Gemini to generate an answer grounded in the document.
8. **Citations:** The answer includes references to supporting document passages and their page numbers.

## Project structure

```text
papermind-pdf-parser/
│
├── backend/
│   ├── services/
│   │   ├── chunk_service.py
│   │   ├── gemini_embedding_service.py
│   │   ├── llm_service.py
│   │   ├── pdf_service.py
│   │   ├── rag_service.py
│   │   ├── s3_service.py
│   │   ├── s3_vector_service.py
│   │   └── secrets_service.py
│   ├── lambda_handler.py
│   ├── main.py
│   └── requirements.txt
│
└── frontend/
    ├── public/
    ├── src/
    ├── package.json
    └── vite.config.js
```

## Running locally

### Prerequisites

- Python 3.12
- Node.js and npm
- AWS credentials with the required S3 and SSM permissions
- A Gemini API key stored in AWS Systems Manager Parameter Store

### Backend

```bash
cd backend

python -m venv venv
```

Activate the environment on Windows:

```cmd
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the FastAPI server:

```bash
uvicorn main:app --reload
```

### Frontend

In another terminal:

```bash
cd frontend

npm ci
```

Create a `.env` file in the frontend directory:

```env
VITE_API_URL=http://localhost:8000
```

Start the development server:

```bash
npm run dev
```

The frontend will be available at `http://localhost:5173`.

## Deployment

The frontend is deployed using AWS Amplify, while the FastAPI backend runs on AWS Lambda and is exposed through API Gateway.

The application uses Amazon S3 for document and embedding storage, and AWS Systems Manager Parameter Store for secure Gemini API key retrieval.

**Note:** The hosted demo may be offline when not in use. Screenshots above demonstrate the application's interface and functionality.

---

**Built as a practical exploration of Retrieval-Augmented Generation, semantic search, and serverless cloud deployment.**
