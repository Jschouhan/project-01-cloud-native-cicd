import os

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://cloudstore_user:cloudstore_local_password@localhost:5432/cloudstore",
)
