import sentry_sdk
from sentry_sdk.integrations.sqlalchemy import SqlalchemyIntegration
from settings import DSN, PG_CONNECTION_URI

import requests

from typing import List
from typing import Optional
from sqlalchemy import ForeignKey
from sqlalchemy import String
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column
from sqlalchemy.orm import relationship
from sqlalchemy.orm import Session
from sqlalchemy import create_engine

# 1. _before_cursor_execute
# 2. _after_cursor_execute

# Individual mapped classes are then created by making subclasses of Base.
# A mapped class typically refers to a single particular database table,
# the name of which is indicated by using the __tablename__ class-level attribute.
class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "user_account"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(30))
    fullname: Mapped[Optional[str]]
    addresses: Mapped[List["Address"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    def __repr__(self) -> str:
        return f"User(id={self.id!r}, name={self.name!r}, fullname={self.fullname!r})"

class Address(Base):
    __tablename__ = "address"
    id: Mapped[int] = mapped_column(primary_key=True)
    email_address: Mapped[str]
    user_id: Mapped[int] = mapped_column(ForeignKey("user_account.id"))
    user: Mapped["User"] = relationship(back_populates="addresses")
    def __repr__(self) -> str:
        return f"Address(id={self.id!r}, email_address={self.email_address!r})"

def create_users():
    engine = create_engine(PG_CONNECTION_URI, echo=True)
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        with sentry_sdk.start_transaction(name="testing_sentry"):
            spongebob = User(
                name="spongebob",
                fullname="Spongebob Squarepants",
                addresses=[Address(email_address="spongebob@sqlalchemy.org")],
            )
            sandy = User(
                name="sandy",
                fullname="Sandy Cheeks",
                addresses=[
                    Address(email_address="sandy@sqlalchemy.org"),
                    Address(email_address="sandy@squirrelpower.org"),
                ],
            )
            patrick = User(name="patrick", fullname="Patrick Star")
            session.add_all([spongebob, sandy, patrick])
            requests.get("https://www.example.com")
            session.commit()


def main():
    sentry_sdk.init(
        dsn = DSN,
        debug = True,
        integrations=[SqlalchemyIntegration()],
        traces_sample_rate=1.0,
    )
    create_users()

if __name__ == '__main__':
    main()
