from pathlib import Path

from paihang_kb import config


def test_default_env_file_uses_macos_application_support(monkeypatch):
    monkeypatch.setattr(config.os, "name", "posix")
    assert config.default_env_file() == (
        Path.home() / "Library/Application Support/<UserName>/knowledge-service/config/.env"
    )


def test_default_env_file_uses_windows_local_app_data(monkeypatch):
    assert config.default_env_file(
        platform_name="nt", local_app_data="C:/Users/<UserName>/AppData/Local"
    ) == Path(
        "C:/Users/<UserName>/AppData/Local/<UserName>/knowledge-service/config/.env"
    )


def test_settings_support_siliconflow_provider(tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text(
        "\n".join(
            [
                "DATABASE_URL=postgresql://user:pass@127.0.0.1:5432/db",
                "KNOWLEDGE_SERVICE_API_TOKEN=token",
                "KNOWLEDGE_DEFAULT_COLLECTION=paihang-global-v4-siliconflow-qwen3-text06b",
                "EMBEDDING_PROVIDER=siliconflow",
                "EMBEDDING_MODEL=Qwen/Qwen3-Embedding-0.6B",
                "EMBEDDING_DIMENSIONS=768",
                "EMBEDDING_API_KEY=sf-test-key",
                "EMBEDDING_QUERY_PREFIX=",
                "EMBEDDING_PASSAGE_PREFIX=",
            ]
        ),
        encoding="utf-8",
    )
    monkeypatch.setenv("<UserName>_KB_ENV_FILE", str(env_file))
    config.get_settings.cache_clear()

    settings = config.get_settings()

    assert settings.default_collection == "paihang-global-v4-siliconflow-qwen3-text06b"
    assert settings.embedding_provider == "siliconflow"
    assert settings.embedding_model == "Qwen/Qwen3-Embedding-0.6B"
    assert settings.embedding_dimensions == 768
    assert settings.embedding_api_key == "sf-test-key"
