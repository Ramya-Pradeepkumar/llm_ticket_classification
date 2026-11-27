from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints


class ClassificationRequest(BaseModel):
    message: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=4000)]


class ClassificationResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    category: Literal["Billing", "Technical Support", "Account Issues", "General Inquiry"]
    probability: float = Field(ge=0, le=1, description="Estimated confidence in the category.")
    reason: str = Field(description="One short sentence grounded in the ticket.")
