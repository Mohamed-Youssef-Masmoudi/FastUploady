from pydantic_settings import BaseSettings , SettingsConfigDict
from  pydantic import SecretStr
from  ..envpath import get_env

class AuthSetting(BaseSettings):
    model_config = SettingsConfigDict(env_file=get_env(__file__),extra="ignore")
    JWT_ACCESS:SecretStr
    JWT_REFRESH:SecretStr
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
authSetting = AuthSetting()