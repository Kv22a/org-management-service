from functools import lru_cache

from pydantic import BaseSettings, Field


class Settings(BaseSettings):
    mongodb_uri: str = Field("mongodb://localhost:27017", env="MONGODB_URI")
    master_db_name: str = Field("org_master", env="MASTER_DB_NAME")
    jwt_secret: str = Field("change_me", env="JWT_SECRET")
    jwt_algorithm: str = Field("HS256", env="JWT_ALGORITHM")
    jwt_expire_minutes: int = Field(60, env="JWT_EXPIRE_MINUTES")

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache
def get_settings() -> Settings:
    return Settings()
