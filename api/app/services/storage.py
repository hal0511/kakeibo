"""レシート画像の置き場。環境ごとに実装を差し替える (local → 今後 gcs)。"""

from pathlib import Path
from typing import Protocol

from app.config import settings


class Storage(Protocol):
    def save(self, name: str, data: bytes) -> str:
        """保存して、後で読み出すためのパスを返す。"""
        ...

    def load(self, path: str) -> bytes: ...


class LocalStorage:
    def __init__(self, base_dir: str) -> None:
        self.base = Path(base_dir)

    def save(self, name: str, data: bytes) -> str:
        self.base.mkdir(parents=True, exist_ok=True)
        # ディレクトリ部分を捨てて、置き場の外へ書かれないようにする
        target = self.base / Path(name).name
        target.write_bytes(data)
        return target.name

    def load(self, path: str) -> bytes:
        return (self.base / Path(path).name).read_bytes()


def get_storage() -> Storage:
    if settings.storage_backend == "local":
        return LocalStorage(settings.storage_local_dir)
    raise ValueError(f"未対応の STORAGE_BACKEND: {settings.storage_backend}")
