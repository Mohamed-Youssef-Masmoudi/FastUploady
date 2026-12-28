from typing import Annotated

from pydantic_settings import BaseSettings , SettingsConfigDict
from pydantic import SecretStr , RedisDsn , PostgresDsn,model_validator
from enum import Enum
class Environment(str,Enum):
    development="development"
    staging="staging"
    production="Production"



class AppSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env",env_file_encoding="utf-8",extra="ignore")

    app_name:str="MediaUpload"


    DATABASE_URL:PostgresDsn

    ENVIRONMENT:Environment=Environment.development

    CORS_ORIGINS:list[str]

    CORS_ORIGINS_REGEX:list[str]

    CORS_HEADERS:list[str]



    APP_version:str="1.0"
appSetting = AppSettings()


