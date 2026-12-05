from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str = "mysql+pymysql://hrm_user:hrm_pass@localhost:3306/hrm_db"
    SECRET_KEY: str = "change_this_secret_key_for_hrm_jwt"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480

    model_config = SettingsConfigDict(env_file="../deploy/.env", extra="ignore")


settings = Settings()
