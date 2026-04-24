from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models import Ticket, TicketCategory


async def classify_ticket(session: AsyncSession, ticket_id: int, category: TicketCategory):
    result = await session.execute(select(Ticket).where(Ticket.id == ticket_id))
    ticket = result.scalar_one_or_none()
    if ticket:
        ticket.category = category
        await session.commit()
    return ticket


async def get_ticket(session: AsyncSession, ticket_id: int):
    result = await session.execute(select(Ticket).where(Ticket.id == ticket_id))
    return result.scalar_one_or_none()


async def create_ticket(session: AsyncSession, subject: str, description: str):
    ticket = Ticket(subject=subject, description=description)
    session.add(ticket)
    await session.commit()
    await session.refresh(ticket)
    return ticket