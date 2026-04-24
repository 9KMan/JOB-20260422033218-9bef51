from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import List, Optional

from app.config import settings
from app.database import get_session, init_db
from app.models import Ticket, TicketCategory, FAQ
from app.services.rag_service import RAGService
from app.services.ticket_classifier import create_ticket, get_ticket

app = FastAPI(title="Customer Support AI API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TicketCreate(BaseModel):
    subject: str
    description: str


class TicketResponse(BaseModel):
    id: int
    subject: str
    description: str
    category: Optional[str] = None
    status: str


class ChatRequest(BaseModel):
    question: str


class ChatResponse(BaseModel):
    answer: str
    relevant_faqs: List[dict] = []


class FAQCreate(BaseModel):
    question: str
    answer: str


@app.on_event("startup")
async def startup():
    await init_db()


@app.post("/tickets/", response_model=TicketResponse)
async def create_ticket_endpoint(ticket: TicketCreate, session: AsyncSession = Depends(get_session)):
    new_ticket = await create_ticket(session, ticket.subject, ticket.description)
    return new_ticket


@app.get("/tickets/{ticket_id}", response_model=TicketResponse)
async def get_ticket_endpoint(ticket_id: int, session: AsyncSession = Depends(get_session)):
    ticket = await get_ticket(session, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket


@app.post("/tickets/{ticket_id}/classify")
async def classify_ticket_endpoint(ticket_id: int, session: AsyncSession = Depends(get_session)):
    from openai import OpenAI
    client = OpenAI(api_key=settings.openai_api_key or "")

    ticket = await get_ticket(session, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": "Classify this support ticket into one of these categories: billing, technical, general. Respond with ONLY the category name."},
            {"role": "user", "content": f"Subject: {ticket.subject}\nDescription: {ticket.description}"}
        ]
    )
    category_text = response.choices[0].message.content.strip().lower()

    if "billing" in category_text:
        ticket.category = TicketCategory.BILLING
    elif "technical" in category_text:
        ticket.category = TicketCategory.TECHNICAL
    else:
        ticket.category = TicketCategory.GENERAL

    await session.commit()
    return {"category": ticket.category.value}


@app.post("/chat/", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest, session: AsyncSession = Depends(get_session)):
    if not settings.openai_api_key:
        raise HTTPException(status_code=500, detail="OpenAI API key not configured")

    rag_service = RAGService(settings.openai_api_key)
    answer = await rag_service.answer_faq(session, request.question)

    relevant_faqs = await rag_service.find_relevant_faqs(session, request.question, top_k=3)
    faq_list = [{"question": f.question, "answer": f.answer} for f in relevant_faqs]

    return ChatResponse(answer=answer, relevant_faqs=faq_list)


@app.post("/faqs/", response_model=dict)
async def create_faq_endpoint(faq: FAQCreate, session: AsyncSession = Depends(get_session)):
    from app.services.rag_service import RAGService

    new_faq = FAQ(question=faq.question, answer=faq.answer)
    session.add(new_faq)
    await session.commit()
    await session.refresh(new_faq)

    if settings.openai_api_key:
        rag_service = RAGService(settings.openai_api_key)
        embedding = await rag_service.get_embedding(faq.question)
        new_faq.embedding = embedding
        await session.commit()

    return {"id": new_faq.id, "question": new_faq.question, "answer": new_faq.answer}


@app.get("/health/")
async def health_check():
    return {"status": "healthy"}