import httpx

from app.config import BITNET_URL
from app.prompts import SYSTEM_PROMPT
from app.services.model_service import ModelService


class BitNetService(ModelService):

    def __init__(self):
        self.url = f"{BITNET_URL}/v1/chat/completions"

        self.client = httpx.AsyncClient(
            timeout=5.0,
            limits=httpx.Limits(
                max_connections=50,
                max_keepalive_connections=20,
            ),
        )

    def model_name(self) -> str:
        return "bitnet-b1.58-2B-4T"

    async def generate(self, query: str) -> str:

        payload = {
            "messages": [
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT,
                },
                {
                    "role": "user",
                    "content": query,
                },
            ],
            "temperature": 0,
            "max_tokens": 128,
            "stream": False,
        }

        response = await self.client.post(
            self.url,
            json=payload,
        )

        response.raise_for_status()

        data = response.json()

        return data["choices"][0]["message"]["content"]
