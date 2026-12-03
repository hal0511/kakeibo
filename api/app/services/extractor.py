"""レシート画像から明細を抽出する。環境ごとに実装を差し替える。

ExtractedReceipt が抽出結果の契約 (レーンBの成果物)。
実装: dummy (固定値) → 今後 ollama / gemini。
"""

from datetime import date
from typing import Protocol

from pydantic import BaseModel

from app.config import settings


class ExtractedItem(BaseModel):
    name: str
    amount: int
    # 費目名の推定。categories.name と突き合わせる。分からなければ None。
    category: str | None = None


class ExtractedReceipt(BaseModel):
    payee: str
    paid_on: date
    # 実際に支払った総額 (税込・値引き後)
    total_amount: int
    items: list[ExtractedItem]


class Extractor(Protocol):
    def extract(self, image: bytes) -> ExtractedReceipt: ...


class DummyExtractor:
    """LLMを呼ばずに固定の結果を返す。開発とテスト用。"""

    def extract(self, image: bytes) -> ExtractedReceipt:
        return ExtractedReceipt(
            payee="ダミースーパー",
            paid_on=date(2026, 1, 1),
            total_amount=1078,
            items=[
                ExtractedItem(name="牛乳", amount=248, category="食費"),
                ExtractedItem(name="卵", amount=298, category="食費"),
                ExtractedItem(name="洗剤", amount=434, category="日用品"),
            ],
        )


def get_extractor() -> Extractor:
    if settings.extractor_backend == "dummy":
        return DummyExtractor()
    raise ValueError(f"未対応の EXTRACTOR_BACKEND: {settings.extractor_backend}")
