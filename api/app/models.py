"""DBスキーマ。docs/requirements.md の「データモデル」と対応する。

金額はすべて円の整数。按分割合は口座名義人 (owner) の負担率を 0〜100 の整数で持つ。
列の値の種類は文字列 + CHECK制約で表す (PostgresのENUM型は変更が面倒なため)。
"""

from datetime import date, datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    MetaData,
    String,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

# 人: owner = 共通口座の名義人 / partner = 相手
PERSONS = ("owner", "partner")
# 支払元: pool = 共通口座 / owner, partner = その人の立替
PAID_BY = ("pool", "owner", "partner")
# 入力方法
SOURCES = ("receipt", "manual", "fixed")
# 状態: draft = 確認前 (集計に入れない) / confirmed = 確認済み
STATUSES = ("draft", "confirmed")
# 明細の区分: shared = 共有 / owner, partner = その人の個人分
ALLOCATIONS = ("shared", "owner", "partner")
# 資金移動: deposit = 人→共通口座 / refund = 共通口座→人
TRANSFER_KINDS = ("deposit", "refund")


def _in(column: str, values: tuple[str, ...]) -> str:
    quoted = ", ".join(f"'{v}'" for v in values)
    return f"{column} IN ({quoted})"


class Base(DeclarativeBase):
    metadata = MetaData(
        naming_convention={
            "ix": "ix_%(column_0_label)s",
            "uq": "uq_%(table_name)s_%(column_0_name)s",
            "ck": "ck_%(table_name)s_%(constraint_name)s",
            "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
            "pk": "pk_%(table_name)s",
        }
    )


class User(Base):
    __tablename__ = "users"
    __table_args__ = (CheckConstraint(_in("role", PERSONS), name="role"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    role: Mapped[str] = mapped_column(String(16), unique=True)
    name: Mapped[str] = mapped_column(String(64))
    email: Mapped[str] = mapped_column(String(255), unique=True)


class Category(Base):
    """費目。固定費は月予算を持つ (予算 − 実額 が貯金になる)。"""

    __tablename__ = "categories"
    __table_args__ = (
        CheckConstraint("default_owner_share_pct BETWEEN 0 AND 100", name="share_range"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(64), unique=True)
    default_owner_share_pct: Mapped[int] = mapped_column(Integer, default=50)
    is_fixed_cost: Mapped[bool] = mapped_column(Boolean, default=False)
    monthly_budget: Mapped[int | None] = mapped_column(Integer)


class Expense(Base):
    """支出1件 (レシート1枚、手入力1件、固定費の引き落とし1回)。"""

    __tablename__ = "expenses"
    __table_args__ = (
        CheckConstraint(_in("paid_by", PAID_BY), name="paid_by"),
        CheckConstraint(_in("source", SOURCES), name="source"),
        CheckConstraint(_in("status", STATUSES), name="status"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    paid_on: Mapped[date] = mapped_column(Date, index=True)
    payee: Mapped[str] = mapped_column(String(128))
    # 実際に支払った総額。明細合計との差は調整行で吸収する。
    total_amount: Mapped[int] = mapped_column(Integer)
    paid_by: Mapped[str] = mapped_column(String(16))
    source: Mapped[str] = mapped_column(String(16))
    status: Mapped[str] = mapped_column(String(16), default="draft")
    image_path: Mapped[str | None] = mapped_column(String(512))
    memo: Mapped[str | None] = mapped_column(String(512))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    items: Mapped[list["ExpenseItem"]] = relationship(
        back_populates="expense", cascade="all, delete-orphan"
    )


class ExpenseItem(Base):
    """明細1行。"""

    __tablename__ = "expense_items"
    __table_args__ = (
        CheckConstraint(_in("allocation", ALLOCATIONS), name="allocation"),
        CheckConstraint(
            "owner_share_pct IS NULL OR owner_share_pct BETWEEN 0 AND 100", name="share_range"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    expense_id: Mapped[int] = mapped_column(ForeignKey("expenses.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(128))
    amount: Mapped[int] = mapped_column(Integer)
    category_id: Mapped[int | None] = mapped_column(ForeignKey("categories.id"))
    allocation: Mapped[str] = mapped_column(String(16), default="shared")
    # 共有分の owner 負担率。確定時にカテゴリの既定値をここへコピーする。
    owner_share_pct: Mapped[int | None] = mapped_column(Integer)
    # 税・値引き調整行 (支払総額 − 明細合計)
    is_adjustment: Mapped[bool] = mapped_column(Boolean, default=False)

    expense: Mapped[Expense] = relationship(back_populates="items")
    category: Mapped[Category | None] = relationship()


class Transfer(Base):
    """人と共通口座の間の資金移動。"""

    __tablename__ = "transfers"
    __table_args__ = (
        CheckConstraint(_in("person", PERSONS), name="person"),
        CheckConstraint(_in("kind", TRANSFER_KINDS), name="kind"),
        CheckConstraint("amount > 0", name="amount_positive"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    transferred_on: Mapped[date] = mapped_column(Date, index=True)
    person: Mapped[str] = mapped_column(String(16))
    kind: Mapped[str] = mapped_column(String(16))
    amount: Mapped[int] = mapped_column(Integer)
    memo: Mapped[str | None] = mapped_column(String(512))


class MonthClosing(Base):
    """月締め。締めた月の支出は変更不可。修正は翌月の「調整金」で記録する。"""

    __tablename__ = "month_closings"

    id: Mapped[int] = mapped_column(primary_key=True)
    # 対象月 "YYYY-MM"
    month: Mapped[str] = mapped_column(String(7), unique=True)
    closed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    # その月の立替を翌月の入金と相殺したか
    advances_offset: Mapped[bool] = mapped_column(Boolean, default=False)
