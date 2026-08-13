import os
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()


BASE_DIR = Path(__file__).resolve().parent.parent


MODEL_PROVIDER = os.getenv(
    "MODEL_PROVIDER",
    "bitnet",
).lower()


BITNET_URL = os.getenv(
    "BITNET_URL",
    "http://127.0.0.1:8080",
)


SMOLLM_URL = os.getenv(
    "SMOLLM_URL",
    "http://127.0.0.1:8081",
)


BITNET_MODEL_PATH = BASE_DIR / os.getenv(
    "BITNET_MODEL_PATH",
    "model/bitnet/ggml-model-i2_s.gguf",
)


SMOLLM_MODEL_PATH = BASE_DIR / os.getenv(
    "SMOLLM_MODEL_PATH",
    "model/smollm/model.gguf",
)
