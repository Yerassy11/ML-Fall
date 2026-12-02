from contextlib import closing
from pathlib import Path
import sqlite3

from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split

DB_PATH = Path(__file__).resolve().parent / 'iris.db'


def init_db(db_path=DB_PATH):
    iris = load_iris()
    # Use held-out Iris samples as batch inputs.
    _, X_test, _, _ = train_test_split(
        iris.data, iris.target, test_size=0.2, random_state=42,
        stratify=iris.target,
    )
    with closing(sqlite3.connect(db_path)) as conn, conn:
        conn.execute('PRAGMA foreign_keys = ON')
        conn.execute('''CREATE TABLE IF NOT EXISTS input_data (
            id INTEGER PRIMARY KEY,
            sepal_length REAL NOT NULL,
            sepal_width REAL NOT NULL,
            petal_length REAL NOT NULL,
            petal_width REAL NOT NULL
        )''')
        conn.execute('''CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY REFERENCES input_data(id),
            prediction TEXT NOT NULL,
            prediction_timestamp TEXT NOT NULL
        )''')
        conn.executemany('''INSERT OR IGNORE INTO input_data
            (id, sepal_length, sepal_width, petal_length, petal_width)
            VALUES (?, ?, ?, ?, ?)''',
            [(i, *map(float, row)) for i, row in enumerate(X_test, 1)])
        count = conn.execute('SELECT COUNT(*) FROM input_data').fetchone()[0]
    print(f'Database ready: {Path(db_path).name}; input rows: {count}')


if __name__ == '__main__':
    init_db()
