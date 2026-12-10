"""DBスキーマ"""

from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    metadata = MetaData(
        naming_convention={
            "ix": "ix_%(column_0_label)s",  # index
            "uq": "uq_%(table_name)s_%(column_0_name)s",  # unique　NULLもok
            "ck": "ck_%(table_name)s_%(constraint_name)s",  # check 0以上などの条件設定を行う
            "fk": "fk_%(table_name)s_%(column_0_name)s",  # foreign
            "pk": "pk_%(table_name)s",  # primary NULLは禁止
        }
    )
