SYSTEM_PROMPT = """
Extract product search information.

Return valid JSON only.

Schema:
{
  "intent": "product_search",
  "product": null,
  "quantity": {
    "value": null,
    "unit": null
  },
  "attributes": {},
  "location": null
}

Rules:
- Never invent values.
- No explanation.
- No markdown.
- Put quality, grade, count, thickness, material and specifications inside attributes.
"""
