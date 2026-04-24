from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models import FAQ
import numpy as np


class RAGService:
    def __init__(self, openai_api_key: str):
        self.openai_api_key = openai_api_key

    async def get_embedding(self, text: str) -> List[float]:
        from openai import OpenAI
        client = OpenAI(api_key=self.openai_api_key)
        response = client.embeddings.create(
            model="text-embedding-3-small",
            input=text
        )
        return response.data[0].embedding

    async def find_relevant_faqs(self, session: AsyncSession, query: str, top_k: int = 5) -> List[FAQ]:
        query_embedding = await self.get_embedding(query)
        result = await session.execute(select(FAQ))
        faqs = result.scalars().all()

        similarities = []
        for faq in faqs:
            if faq.embedding:
                similarity = np.dot(query_embedding, faq.embedding)
                similarities.append((faq, similarity))

        similarities.sort(key=lambda x: x[1], reverse=True)
        return [faq for faq, _ in similarities[:top_k]]

    async def generate_answer(self, context: str, question: str) -> str:
        from openai import OpenAI
        client = OpenAI(api_key=self.openai_api_key)
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are a helpful customer support assistant. Use the provided context to answer questions."},
                {"role": "context", "content": context},
                {"role": "user", "content": question}
            ]
        )
        return response.choices[0].message.content

    async def answer_faq(self, session: AsyncSession, question: str) -> str:
        relevant_faqs = await self.find_relevant_faqs(session, question)
        if not relevant_faqs:
            return "I couldn't find relevant information in our knowledge base."
        context = "\n".join([f"Q: {faq.question}\nA: {faq.answer}" for faq in relevant_faqs])
        return await self.generate_answer(context, question)