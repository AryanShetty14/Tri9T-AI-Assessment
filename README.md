# AI Document Intelligence Backend

A FastAPI-based backend that ingests PDF documents, builds a hierarchical document structure, supports document versioning and search, and generates AI-powered QA test cases using Google Gemini.

## Features:
- PDF document ingestion
- Hierarchical document parsing
- Document versioning
- Browse document hierarchy
- Search document content
- Version-pinned selections
- AI-powered QA generation using Google Gemini

## Tech Stack:
- FastAPI
- Python
- SQLAlchemy
- SQLite
- Google Gemini
- PyMuPDF
- Pydantic

## Installation:
pip install -r requirements.txt

## Run:
python -m uvicorn app.main:app --reload

## Open Swagger UI:
http://127.0.0.1:8000/docs

## API Workflow:
PDF -> Ingest -> Browse -> Search -> Selection -> Generate

## API Endpoints:
- POST (`/ingest`) : Upload and parse a PDF document 
- GET (`/browse`) : Browse the document hierarchy 
- GET (`/search`) : Search headings and document content 
- POST (`/selection`) : Create a version-pinned selection 
- POST (`/generate`) : Generate AI-powered QA test cases 
