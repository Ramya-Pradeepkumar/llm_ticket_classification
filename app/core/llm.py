from langchain_openai import ChatOpenAI

from app.core.config import OPENAI_MODEL, get_settings
from app.schemas.classification_schema import ClassificationResponse


def get_classifier():
    settings = get_settings()
    if not settings.openai_api_key.get_secret_value().strip():
        raise ClassifierNotConfigured

    model = ChatOpenAI(
        model=OPENAI_MODEL,
        api_key=settings.openai_api_key,
        timeout=20,
        max_retries=1,
    )
    return model.with_structured_output(ClassificationResponse, method="json_schema", strict=True)


class ClassifierNotConfigured(Exception):
    pass
