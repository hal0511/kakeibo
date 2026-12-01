from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """環境変数から読む設定。dev / home / cloud の違いはここだけに出る。"""

    database_url: str = "sqlite:///./dev.db"

    # レシート画像の置き場: local (今後 gcs を追加)
    storage_backend: str = "local"
    storage_local_dir: str = "./data/receipts"

    # レシート抽出: dummy (今後 ollama / gemini を追加)
    extractor_backend: str = "dummy"


settings = Settings()
