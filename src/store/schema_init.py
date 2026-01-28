from __future__ import annotations
import os
from .db import connect, exec_script
from .schema import SCHEMA_SQL


def init_db(db_path: str) -> None:
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = connect(db_path)
    try:
        exec_script(conn, SCHEMA_SQL)
    finally:
        conn.close()
