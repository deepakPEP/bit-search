import json
import re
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


def normalize_marketplace_result(result: dict) -> dict:
    normalized = dict(result)

    product_name = normalized.get("productName")
    attributes = normalized.get("attributes")

    if not isinstance(attributes, dict):
        attributes = {}

    # ---------------------------------------------------------
    # Normalize quantity key
    # ---------------------------------------------------------

    if "quantity" not in attributes:
        for alternative_key in ["weight", "amount", "qty", "volume", "count"]:
            value = attributes.get(alternative_key)

            if isinstance(value, str) and value.strip():
                attributes["quantity"] = value.strip()
                attributes.pop(alternative_key, None)
                break

    # ---------------------------------------------------------
    # Normalize intended use
    # ---------------------------------------------------------

    use_value = attributes.get("use")

    if isinstance(use_value, str):
        use_value = use_value.strip()

        use_value = re.sub(
            r"\s+use$",
            "",
            use_value,
            flags=re.IGNORECASE,
        )

        attributes["use"] = use_value.strip()

    # ---------------------------------------------------------
    # Recover misplaced location from attributes
    # ---------------------------------------------------------

    location = normalized.get("location")

    if not isinstance(location, str) or not location.strip():
        misplaced_location = attributes.get("location")

        if isinstance(misplaced_location, str) and misplaced_location.strip():
            normalized["location"] = misplaced_location.strip()
            attributes.pop("location", None)

    else:
        normalized["location"] = location.strip()
        attributes.pop("location", None)

    # Never allow category inside attributes
    attributes.pop("category", None)

    # ---------------------------------------------------------
    # Normalize grade
    # ---------------------------------------------------------

    grade_value = attributes.get("grade")

    if isinstance(grade_value, str):
        grade_value = grade_value.strip()

        if len(grade_value) == 1 and grade_value.isalpha():
            attributes["grade"] = f"Grade {grade_value.upper()}"

    # ---------------------------------------------------------
    # Clean productName
    # ---------------------------------------------------------

    if isinstance(product_name, str):
        cleaned_product = product_name.strip()

        # Remove leading explicit quantity if BitNet left it in productName
        quantity = attributes.get("quantity")

        if isinstance(quantity, str) and quantity.strip():
            cleaned_product = re.sub(
                rf"^\s*{re.escape(quantity.strip())}\s*",
                "",
                cleaned_product,
                flags=re.IGNORECASE,
            )

        # Also remove common quantity expressions directly
        cleaned_product = re.sub(
            r"^\s*\d+(?:\.\d+)?\s*(?:kg|kgs|kilogram|kilograms|ton|tons|tonne|tonnes|g|gram|grams|lb|lbs|litre|litres|liter|liters|ml|pieces|piece|pcs)\b\s*",
            "",
            cleaned_product,
            flags=re.IGNORECASE,
        )

        # Remove intended-use phrase from product
        cleaned_product = re.sub(
            r"\s+for\s+.+?\s+use\b",
            "",
            cleaned_product,
            flags=re.IGNORECASE,
        )

        # Remove location phrase if BitNet left it inside the product
        location_value = normalized.get("location")

        if isinstance(location_value, str) and location_value.strip():
            escaped_location = re.escape(location_value.strip())

            cleaned_product = re.sub(
                rf"\s+(?:in|from|near|at|around|within|based\s+in)\s+{escaped_location}\s*$",
                "",
                cleaned_product,
                flags=re.IGNORECASE,
            )

        cleaned_product = re.sub(
            r"\s+",
            " ",
            cleaned_product,
        ).strip(" ,-")

        normalized["productName"] = cleaned_product

    # ---------------------------------------------------------
    # Deterministic category correction
    # ---------------------------------------------------------

    product_lower = str(
        normalized.get("productName", "")
    ).lower()

    food_agriculture_terms = [
        "fertiliser",
        "fertilizer",
        "fertilisers",
        "fertilizers",
        "seed",
        "seeds",
        "crop",
        "crops",
        "grain",
        "grains",
        "pulse",
        "pulses",
        "animal feed",
        "farm input",
        "farm inputs",
        "agriculture",
        "agricultural",
    ]

    raw_material_terms = [
        "cotton yarn",
        "textile yarn",
        "yarn",
        "fibre",
        "fiber",
        "fibres",
        "fibers",
        "polymer",
        "polymers",
        "resin",
        "resins",
        "chemical",
        "chemicals",
        "metal",
        "metals",
    ]

    apparel_terms = [
        "shirt",
        "shirts",
        "t-shirt",
        "t-shirts",
        "trouser",
        "trousers",
        "dress",
        "dresses",
        "garment",
        "garments",
        "clothing",
        "footwear",
    ]

    automotive_terms = [
        "car",
        "cars",
        "truck",
        "trucks",
        "motorcycle",
        "motorcycles",
        "vehicle",
        "vehicles",
        "tyre",
        "tyres",
        "tire",
        "tires",
    ]

    if any(term in product_lower for term in food_agriculture_terms):
        normalized["category"] = "Food & Agriculture"

    elif any(term in product_lower for term in raw_material_terms):
        normalized["category"] = "Raw Materials & Chemicals"

    elif any(term in product_lower for term in apparel_terms):
        normalized["category"] = "Apparel & Fashion"

    elif any(term in product_lower for term in automotive_terms):
        normalized["category"] = "Automotive & Transport"

    # ---------------------------------------------------------
    # Final attributes
    # ---------------------------------------------------------

    normalized["attributes"] = attributes

    return normalized


@router.post("/search")
async def search(request: SearchRequest):
    total_start = time.perf_counter()

    inference_start = time.perf_counter()

    try:
        response = await model_service.generate(request.query)

    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Model inference failed: {exc}",
        )

    inference_ms = (
        time.perf_counter() - inference_start
    ) * 1000

    try:
        parsed = extract_json(response)

        result = normalize_marketplace_result(parsed)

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
        "intent": result,
        "inference_ms": round(inference_ms, 2),
        "total_ms": round(total_ms, 2),
    }
