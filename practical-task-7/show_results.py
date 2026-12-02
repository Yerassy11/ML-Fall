from contextlib import closing
import sqlite3
from init_db import DB_PATH

with closing(sqlite3.connect(DB_PATH)) as conn, conn:
    print('Input rows:', conn.execute('SELECT COUNT(*) FROM input_data').fetchone()[0])
    print('Predictions:', conn.execute('SELECT COUNT(*) FROM predictions').fetchone()[0])
    print('id | prediction | prediction_timestamp (UTC)')
    for row in conn.execute('SELECT * FROM predictions ORDER BY id'):
        print(*row, sep=' | ')
