# Customer Support AI Application

AI-powered customer support with RAG chatbot and automatic ticket classification.

## Features

- **RAG Chatbot**: FAQ-based assistant using OpenAI embeddings and pgvector
- **Ticket Classification**: Automatic categorization into billing/technical/general
- **Full-Stack**: React frontend, FastAPI backend, PostgreSQL/pgvector

## Setup

```bash
# Backend
cd backend
pip install -r requirements.txt

# Run with Docker
docker-compose up -d

# Or run locally (requires PostgreSQL with pgvector)
uvicorn app.main:app --reload
```

## Environment Variables

```
OPENAI_API_KEY=sk-...
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/support_app
```

## API Endpoints

- `POST /tickets/` - Create ticket
- `GET /tickets/{id}` - Get ticket
- `POST /tickets/{id}/classify` - Classify ticket via LLM
- `POST /chat/` - RAG-powered FAQ chat
- `POST /faqs/` - Add FAQ to knowledge base

## Tech Stack

- FastAPI, SQLAlchemy, PostgreSQL, pgvector
- OpenAI GPT-4o for classification
- React frontend with nginx
- Docker containers