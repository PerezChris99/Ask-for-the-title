from app.config import Settings


def test_managed_postgresql_url_is_normalized_for_asyncpg():
    settings = Settings(database_url="postgresql://asktitle:secret@db.example.com:5432/asktitle")

    assert settings.database_url == "postgresql+asyncpg://asktitle:secret@db.example.com:5432/asktitle"


def test_legacy_postgres_url_is_normalized_for_asyncpg():
    settings = Settings(database_url="postgres://asktitle:secret@db.example.com:5432/asktitle")

    assert settings.database_url == "postgresql+asyncpg://asktitle:secret@db.example.com:5432/asktitle"


def test_existing_asyncpg_url_is_preserved():
    value = "postgresql+asyncpg://asktitle:secret@db.example.com:5432/asktitle"
    assert Settings(database_url=value).database_url == value


def test_render_external_url_sets_same_origin_public_urls():
    settings = Settings(render_external_url="https://ask-for-the-title.onrender.com")

    assert settings.public_base_url == "https://ask-for-the-title.onrender.com"
    assert settings.allowed_frontend_origin == "https://ask-for-the-title.onrender.com"


def test_explicit_public_urls_are_not_overwritten_by_render_default():
    settings = Settings(
        public_base_url="https://voice.example.com",
        allowed_frontend_origin="https://app.example.com",
        render_external_url="https://ask-for-the-title.onrender.com",
    )

    assert settings.public_base_url == "https://voice.example.com"
    assert settings.allowed_frontend_origin == "https://app.example.com"


def test_production_rejects_example_jwt_secret():
    import pytest
    from pydantic import SecretStr, ValidationError

    with pytest.raises(ValidationError, match="JWT_SECRET"):
        Settings(
            app_env="production",
            public_base_url="https://ask-for-the-title.onrender.com",
            allowed_frontend_origin="https://ask-for-the-title.onrender.com",
            database_url="postgresql://asktitle:secure-password@db.example.com:5432/asktitle",
            render_external_url="https://ask-for-the-title.onrender.com",
            jwt_secret=SecretStr("replace-with-at-least-32-random-characters"),
            twilio_account_sid="account-id-placeholder",
            twilio_auth_token=SecretStr("test-token"),
            twilio_phone_number="+256700000001",
            google_api_key=SecretStr("test-google-key"),
            admin_email="admin@example.com",
            admin_password_hash="pbkdf2_sha256$310000$salt$digest",
        )
