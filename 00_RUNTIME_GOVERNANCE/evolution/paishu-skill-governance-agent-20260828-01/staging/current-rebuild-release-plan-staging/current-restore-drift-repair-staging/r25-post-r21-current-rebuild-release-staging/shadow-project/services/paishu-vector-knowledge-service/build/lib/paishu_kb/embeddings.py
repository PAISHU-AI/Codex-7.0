from __future__ import annotations

import json
from functools import lru_cache
from threading import Lock
from typing import Iterable
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from .config import Settings, get_settings


class EmbeddingEngine:
    def __init__(self, settings: Settings):
        self.settings = settings
        self._model = None
        self._model_lock = Lock()

    def _load_model(self):
        if self._model is not None:
            return self._model
        # FastAPI serves synchronous endpoints in a worker thread.  Without a
        # lock, simultaneous first requests can instantiate the same torch
        # model twice and leave one instance on the meta device.
        with self._model_lock:
            if self._model is None:
                from sentence_transformers import SentenceTransformer

                self._model = SentenceTransformer(
                    self.settings.embedding_model,
                    device=self.settings.embedding_device,
                    trust_remote_code=False,
                    local_files_only=self.settings.embedding_local_files_only,
                )
        return self._model

    def _encode(self, texts: Iterable[str], *, prefix: str) -> list[list[float]]:
        values = [f"{prefix}{text.strip()}" for text in texts if text.strip()]
        if not values:
            return []
        if self.settings.embedding_provider == "siliconflow":
            return self._encode_siliconflow(values)
        if self.settings.embedding_provider != "local":
            raise RuntimeError(f"Unsupported embedding provider: {self.settings.embedding_provider}")
        return self._encode_local(values)

    def _encode_local(self, values: list[str]) -> list[list[float]]:
        vectors = self._load_model().encode(
            values,
            batch_size=16,
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        return self._normalize_result(vectors)

    def _encode_siliconflow(self, values: list[str]) -> list[list[float]]:
        if not self.settings.embedding_api_key:
            raise RuntimeError("EMBEDDING_API_KEY is required when EMBEDDING_PROVIDER=siliconflow.")
        payload = json.dumps(
            {
                "model": self.settings.embedding_model,
                "input": values,
                "encoding_format": "float",
                "dimensions": self.settings.embedding_dimensions,
            },
            ensure_ascii=False,
        ).encode("utf-8")
        request = Request(
            self.settings.embedding_api_url,
            data=payload,
            method="POST",
            headers={
                "Accept": "application/json",
                "Authorization": f"Bearer {self.settings.embedding_api_key}",
                "Content-Type": "application/json",
            },
        )
        try:
            with urlopen(request, timeout=self.settings.embedding_request_timeout_seconds) as response:
                body = response.read().decode("utf-8")
        except HTTPError as error:
            detail = error.read().decode("utf-8", errors="replace")[:500]
            raise RuntimeError(f"SiliconFlow embeddings request failed ({error.code}): {detail}") from error
        except URLError as error:
            raise RuntimeError(f"SiliconFlow embeddings endpoint is unavailable: {error.reason}") from error
        value = json.loads(body)
        data = value.get("data")
        if not isinstance(data, list):
            raise RuntimeError("SiliconFlow embeddings response is missing data.")
        ordered = sorted(data, key=lambda item: item.get("index", 0))
        return self._normalize_result([item.get("embedding") for item in ordered])

    def _normalize_result(self, vectors) -> list[list[float]]:
        result = [[float(value) for value in vector] for vector in vectors]
        if any(len(vector) != self.settings.embedding_dimensions for vector in result):
            actual = len(result[0]) if result else 0
            raise RuntimeError(
                "Embedding dimension mismatch: "
                f"model returned {actual}, configuration requires {self.settings.embedding_dimensions}."
            )
        return result

    def query(self, text: str) -> list[float]:
        values = self._encode([text], prefix=self.settings.embedding_query_prefix)
        if not values:
            raise ValueError("query must not be empty")
        return values[0]

    def passages(self, texts: Iterable[str]) -> list[list[float]]:
        return self._encode(texts, prefix=self.settings.embedding_passage_prefix)


@lru_cache(maxsize=1)
def get_embedding_engine() -> EmbeddingEngine:
    return EmbeddingEngine(get_settings())
