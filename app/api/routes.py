from fastapi import APIRouter, HTTPException
from langchain_core.exceptions import OutputParserException
from openai import OpenAIError
from pydantic import ValidationError

from app.core.llm import ClassifierNotConfigured
from app.schemas.classification_schema import ClassificationRequest, ClassificationResponse
from app.services.classification_service import classify_ticket

router = APIRouter()


@router.post(
    "/classify",
    response_model=ClassificationResponse,
    responses={
        502: {"description": "The classification provider returned an error or invalid output."},
        503: {"description": "The server is missing OPENAI_API_KEY."},
    },
)
async def classify(ticket: ClassificationRequest) -> ClassificationResponse:
    try:
        return await classify_ticket(ticket.message)
    except ClassifierNotConfigured:
        raise HTTPException(status_code=503, detail="OPENAI_API_KEY is missing from the server configuration.") from None
    except (OpenAIError, OutputParserException, ValidationError):
        raise HTTPException(status_code=502, detail="Classification provider failed.") from None
