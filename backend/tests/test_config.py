from app.config import Settings


def test_managed_postgresql_url_is_normalized_for_asyncpg():
    settings = Settings(database_url="postgresql://asktitle:secret@db.example.com:5432/asktitle")

    assert settings.database_url == (
        "postgresql+asyncpg://asktitle:secret@db.example.com:5432/asktitle"
    )


def test_legacy_postgres_url_is_normalized_for_asyncpg():
    settings = Settings(database_url="postgres://asktitle:secret@db.example.com:5432/asktitle")

    assert settings.database_url == (
        "postgresql+asyncpg://asktitle:secret@db.example.com:5432/asktitle"
    )


def test_existing_asyncpg_url_is_preserved():
    value = "postgresql+asyncpg://asktitle:secret@db.example.com:5432/asktitle"
    assert Settings(database_url=value).database_url == value
