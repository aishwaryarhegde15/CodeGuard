from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str

    DATABASE_URL: str

    REDIS_HOST: str
    REDIS_PORT: int

    JWT_SECRET: str
    JWT_ALGORITHM: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int

    class Config:
        env_file = ".env"

settings = Settings()
