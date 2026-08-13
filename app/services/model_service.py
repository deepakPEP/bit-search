from abc import ABC, abstractmethod

from app.config import MODEL_PROVIDER


class ModelService(ABC):

    @abstractmethod
    async def generate(self, query: str) -> str:
        pass

    @abstractmethod
    def model_name(self) -> str:
        pass


def get_model_service() -> ModelService:

    if MODEL_PROVIDER == "bitnet":
        from app.services.bitnet_service import BitNetService

        return BitNetService()

    if MODEL_PROVIDER == "smollm":
        from app.services.smollm_service import SmolLMService

        return SmolLMService()

    raise ValueError(
        f"Unsupported MODEL_PROVIDER: {MODEL_PROVIDER}"
    )
