from langchain_core.exceptions import OutputParserException

from app.core.llm import get_classifier
from app.prompts.classification_prompt import CLASSIFICATION_PROMPT
from app.schemas.classification_schema import ClassificationResponse


async def classify_ticket(message: str) -> ClassificationResponse:
    classifier = CLASSIFICATION_PROMPT | get_classifier()
    result = await classifier.ainvoke({"message": message})
    if result is None:
        raise OutputParserException("The model returned no classification.")
    return result
