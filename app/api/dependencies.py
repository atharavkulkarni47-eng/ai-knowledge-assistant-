
from app.database.sqlite_db import initialize_database


def get_database():
    initialize_database()
    return True
