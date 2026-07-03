# Import all models here so SQLModel.metadata knows about them
# and create_db_and_tables() / Alembic autogenerate picks them up.
from api.models.suite import Suite
from api.models.test_case import TestCase

__all__ = ["Suite", "TestCase"]
