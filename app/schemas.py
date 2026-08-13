from typing import Any

from pydantic import BaseModel, Field


class SearchRequest(BaseModel):
    query: str = Field(
        ...,
        examples=[
            "I am looking for cotton yarn Grade A quality 1 ton in Tiruppur"
        ],
    )


class Quantity(BaseModel):
    value: float | None = None
    unit: str | None = None


class SearchIntent(BaseModel):
    intent: str = "product_search"

    product: str | None = None

    quantity: Quantity | None = None

    attributes: dict[str, Any] = {}

    location: str | None = None


class SearchResponse(BaseModel):
    query: str
    model: str
    intent: SearchIntent

    inference_ms: float
    total_ms: float
