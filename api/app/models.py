"""DBスキーマ"""

from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    metadata = MetaData(
        naming_convention={
            # index
            "ix": "ix_%(column_0_label)s",
            # unique　NULLもok
            "uq": "uq_%(table_name)s_%(column_0_name)s",
            # check 0以上などの条件設定を行う
            "ck": "ck_%(table_name)s_%(constraint_name)s",
            # foreign
            "fk": "fk_%(table_name)s_%(column_0_name)s",
            # primary NULLは禁止
            "pk": "pk_%(table_name)s",
        }
    )
