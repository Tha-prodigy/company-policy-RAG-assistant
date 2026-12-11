
from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.ingestion.pipeline import model
from app.retrieval.vector_store import retrieve_chunks
from app.generation.generator import generate_answer


router = APIRouter()


# Request body
class MakeRequest(BaseModel):
    question: str = Field(min_length=3)


# Response body
class GenResponse(BaseModel):
    question: str
    answer: str


@router.post("/ask", response_model=GenResponse)
def ask_question(request: MakeRequest):

    question = request.question

    # Convert question into an embedding
    question_embedding = model.encode(question)

    # Retrieve relevant policy chunks
    results = retrieve_chunks(question_embedding, top_k=6)

    # Generate an answer using retrieved context
    answer = generate_answer(question, results)

    return GenResponse(
        question=question,
        answer=answer
    )
