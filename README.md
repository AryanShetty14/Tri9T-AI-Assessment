# AI Document Intelligence Backend

A FastAPI backend that ingests PDF documents, versions them, indexes their content, and answers questions using Google Gemini.

## Features

-> PDF ingestion
-> Document versioning
-> Hierarchical document parsing
-> Semantic search
-> Selection creation
-> Retrieval-Augmented Generation (RAG)

## Tech Stack

-> FastAPI
-> SQLAlchemy
-> SQLite
-> Google Gemini
-> Python

## Installation
pip install -r requirements.txt


## Run
python -m uvicorn app.main:app --reload

## Open:
http://127.0.0.1:8000/docs
