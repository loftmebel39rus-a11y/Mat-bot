import os
from dataclasses import dataclass

@dataclass(frozen=True, slots=True)
class Config:
    bot_token: str
    yandex_api_key: str
    yandex_folder_id: str
    webapp_url: str
    data_dir: str = "/data"

def load_config() -> Config:
    return Config(
        bot_token=os.getenv("BOT_TOKEN", ""),
        yandex_api_key=os.getenv("YANDEX_API_KEY", ""),
        yandex_folder_id=os.getenv("YANDEX_FOLDER_ID", ""),
        webapp_url=os.getenv("WEBAPP_URL", "").rstrip("/"),
        data_dir=os.getenv("DATA_DIR", "/data")
    )