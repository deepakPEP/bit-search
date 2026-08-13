import json
import time

from fastapi import APIRouter, HTTPException

from app.schemas import SearchRequest
from app.services.model_service import get_model_service


router = APIRouter()


model_service = get_model_service()


def extract_json(content: str) -> dict:

    content = content.strip()

    if content.startswith("```json"):
        content = content[7:]

    elif content.startswith("```"):
        content = content[3:]

    if content.endswith("```"):
        content = content[:-3]

    content = content.strip()

    return json.loads(content)


@router.post("/search")
async def search(request: SearchRequest):

    total_start = time.perf_counter()

    inference_start = time.perf_counter()

    try:
        response = await model_service.generate(
            request.query
        )

    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Model inference failed: {exc}",
        )

    inference_ms = (
        time.perf_counter() - inference_start
    ) * 1000

    try:
        intent = extract_json(response)

    except json.JSONDecodeError:
        raise HTTPException(
            status_code=422,
            detail={
                "error": "Model returned invalid JSON",
                "model": model_service.model_name(),
                "raw_response": response,
            },
        )

    total_ms = (
        time.perf_counter() - total_start
    ) * 1000

    return {
        "query": request.query,
        "model": model_service.model_name(),
        "intent": intent,
        "inference_ms": round(inference_ms, 2),
        "total_ms": round(total_ms, 2),
    }
