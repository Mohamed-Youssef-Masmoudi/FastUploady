from pathlib import Path

def get_env(file:str):
    return Path(file).resolve().parents[1] / ".env"