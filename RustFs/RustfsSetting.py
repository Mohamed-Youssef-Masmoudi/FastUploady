
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr
from  ..envpath import get_env


class RustSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=get_env(__file__),env_prefix="RUST_",extra="ignore")
    URL:str="http://localhost:9000"
    SECRET_KEY: SecretStr

    ACCESS_KEY: SecretStr
    REGION: str ="us-east-1"
    BUCKET_NAME:str="media"
settings=RustSettings()