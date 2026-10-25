from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
import os
from pathlib import Path

from dotenv import load_dotenv


def default_env_file(
    *, platform_name: str | None = None, local_app_data: str | None = None
) -> Path:
    if (platform_name or os.name) == "nt":
        local_app_data = local_app_data or os.environ.get("LOCALAPPDATA")
        base = Path(local_app_data) if local_app_data else Path.home() / "AppData/Local"
        return base / "<UserName>/knowledge-service/config/.env"
    return Path.home() / "Library/Application Support/<UserName>/knowledge-service/config/.env"


DEFAULT_ENV_FILE = default_env_file()
DEFAULT_TEXT_COLLECTION = "paihang-global-v4-siliconflow-qwen3-text06b"
DEFAULT_TEXT_EMBEDDING_MODEL = "Qwen/Qwen3-Embedding-0.6B"
DEFAULT_VISUAL_EMBEDDING_MODEL = "Qwen/Qwen3-VL-Embedding-8B"
DEFAULT_COLLECTION = DEFAULT_TEXT_COLLECTION
DEFAULT_SILICONFLOW_EMBEDDING_URL = "https://api.siliconflow.cn/v1/embeddings"


@dataclass(frozen=True)
class Settings:
    database_url: str
    api_token: str
    host: str
    port: int
    default_collection: str
    embedding_provider: str
    embedding_model: str
    embedding_dimensions: int
    embedding_device: str
    embedding_local_files_only: bool
    embedding_query_prefix: str
    embedding_passage_prefix: str
    embedding_api_url: str
    embedding_api_key: str | None
    embedding_request_timeout_seconds: int


def load_service_environment(env_file: Path | None = None) -> Path:
    path = env_file or Path(os.environ.get("<UserName>_KB_ENV_FILE", DEFAULT_ENV_FILE))
    if not path.exists():
        raise RuntimeError(f"Knowledge service environment file is missing: {path}")
    load_dotenv(path, override=False)
    return path


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    load_service_environment()
    required = ("DATABASE_URL", "KNOWLEDGE_SERVICE_API_TOKEN")
    missing = [name for name in required if not os.environ.get(name)]
    if missing:
        raise RuntimeError(f"Knowledge service configuration missing: {', '.join(missing)}")
    return Settings(
        database_url=os.environ["DATABASE_URL"],
        api_token=os.environ["KNOWLEDGE_SERVICE_API_TOKEN"],
        host=os.environ.get("KNOWLEDGE_SERVICE_HOST", "127.0.0.1"),
        port=int(os.environ.get("KNOWLEDGE_SERVICE_PORT", "8765")),
        default_collection=os.environ.get("KNOWLEDGE_DEFAULT_COLLECTION", DEFAULT_COLLECTION),
        embedding_provider=os.environ.get("EMBEDDING_PROVIDER", "siliconflow").lower(),
        embedding_model=os.environ.get("EMBEDDING_MODEL", DEFAULT_TEXT_EMBEDDING_MODEL),
        embedding_dimensions=int(os.environ.get("EMBEDDING_DIMENSIONS", "768")),
        embedding_device=os.environ.get("EMBEDDING_DEVICE", "cpu"),
        embedding_local_files_only=os.environ.get("EMBEDDING_LOCAL_FILES_ONLY", "false").lower()
        in {"1", "true", "yes"},
        embedding_query_prefix=os.environ.get("EMBEDDING_QUERY_PREFIX", ""),
        embedding_passage_prefix=os.environ.get("EMBEDDING_PASSAGE_PREFIX", ""),
        embedding_api_url=os.environ.get("EMBEDDING_API_URL", DEFAULT_SILICONFLOW_EMBEDDING_URL),
        embedding_api_key=os.environ.get("EMBEDDING_API_KEY") or None,
        embedding_request_timeout_seconds=int(os.environ.get("EMBEDDING_REQUEST_TIMEOUT_SECONDS", "120")),
    )
