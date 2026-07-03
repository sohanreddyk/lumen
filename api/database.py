from sqlmodel import SQLModel, create_engine, Session
from api.config import settings


def _make_url(url: str) -> str:
    """Ensure psycopg3 driver prefix is present."""
    if url.startswith("postgresql://"):
        return url.replace("postgresql://", "postgresql+psycopg://", 1)
    return url


engine = create_engine(
    _make_url(settings.database_url),
    echo=False,
    pool_pre_ping=True,
)


def create_db_and_tables() -> None:
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session
