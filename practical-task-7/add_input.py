from contextlib import closing
import sqlite3
from init_db import DB_PATH

with closing(sqlite3.connect(DB_PATH)) as conn, conn:
    cursor = conn.execute('''INSERT INTO input_data
        (sepal_length, sepal_width, petal_length, petal_width)
        VALUES (?, ?, ?, ?)''', (5.1, 3.5, 1.4, 0.2))
    new_id = cursor.lastrowid
print(f'New input added: id={new_id}')
