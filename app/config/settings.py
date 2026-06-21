from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "SGHSS VidaPlus"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    PORT: int = 8000

    DATABASE_URL: str = "sqlite:///./database.db"

    JWT_SECRET: str = "troque_em_producao"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRES_HOURS: int = 8
    JWT_REFRESH_EXPIRES_DAYS: int = 7

    BCRYPT_ROUNDS: int = 10

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
