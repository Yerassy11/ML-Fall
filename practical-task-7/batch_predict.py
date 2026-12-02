from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
import sqlite3

import joblib

from init_db import DB_PATH

MODEL_PATH = Path(__file__).resolve().parent / 'model.joblib'


def batch_predict(db_path=DB_PATH, model_path=MODEL_PATH):
    with closing(sqlite3.connect(db_path)) as conn, conn:
        conn.execute('PRAGMA foreign_keys = ON')
        # Read only records without an existing prediction.
        rows = conn.execute('''SELECT i.id, i.sepal_length, i.sepal_width,
                   i.petal_length, i.petal_width
            FROM input_data AS i
            LEFT JOIN predictions AS p ON i.id = p.id
            WHERE p.id IS NULL
            ORDER BY i.id''').fetchall()

        if not rows:
            print('No new input data.', flush=True)
            return 0

        artifact = joblib.load(model_path)
        X = [row[1:] for row in rows]
        labels = artifact['pipeline'].predict(X)
        timestamp = datetime.now(timezone.utc).isoformat(timespec='seconds')
        results = [(row[0], artifact['target_names'][int(label)], timestamp)
                   for row, label in zip(rows, labels)]
        cursor = conn.executemany('''INSERT OR IGNORE INTO predictions
            (id, prediction, prediction_timestamp) VALUES (?, ?, ?)''', results)
        saved = cursor.rowcount
    print(f'[{timestamp}] Saved {saved} predictions.', flush=True)
    return saved


if __name__ == '__main__':
    batch_predict()
