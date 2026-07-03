from sqlmodel import SQLModel, create_engine, Session
from api.config import settings

# psycopg3 requires the postgresql+psycopg:// driver prefix
_db_url = settings.database_url.replace(
    "postgresql://", "postgresql+psycopg://"
)

engine = create_engine(
    _db_url,
    echo=False,
    pool_pre_ping=True,
)


def create_db_and_tables() -> None:
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session
