from contextlib import closing
import sqlite3
import tempfile
import time
import unittest
from pathlib import Path

from init_db import init_db
from batch_predict import batch_predict
from scheduler import run_scheduler


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.db = Path(self.temp.name) / 'test.db'
        init_db(self.db)

    def query(self, sql):
        with closing(sqlite3.connect(self.db)) as conn, conn:
            return conn.execute(sql).fetchall()

    def add_sample(self):
        with closing(sqlite3.connect(self.db)) as conn, conn:
            conn.execute('INSERT INTO input_data VALUES (31, 5.1, 3.5, 1.4, 0.2)')

    def test_schema_and_seed(self):
        self.assertEqual([r[1] for r in self.query('PRAGMA table_info(input_data)')],
                         ['id', 'sepal_length', 'sepal_width', 'petal_length', 'petal_width'])
        self.assertEqual([r[1] for r in self.query('PRAGMA table_info(predictions)')],
                         ['id', 'prediction', 'prediction_timestamp'])
        init_db(self.db)
        self.assertEqual(self.query('SELECT COUNT(*) FROM input_data'), [(30,)])
        self.assertEqual(self.query('SELECT COUNT(*) FROM predictions'), [(0,)])

    def test_batch(self):
        self.assertEqual(batch_predict(self.db), 30)
        rows = self.query('SELECT * FROM predictions')
        self.assertEqual(len(rows), 30)
        self.assertTrue(all(r[1] in ('setosa', 'versicolor', 'virginica') and r[2].endswith('+00:00') for r in rows))
        self.assertEqual(self.query('SELECT COUNT(*) FROM input_data i JOIN predictions p ON i.id=p.id'), [(30,)])

    def test_repeat_no_duplicates(self):
        batch_predict(self.db)
        before = self.query('SELECT * FROM predictions ORDER BY id')
        self.assertEqual(batch_predict(self.db), 0)
        self.assertEqual(self.query('SELECT * FROM predictions ORDER BY id'), before)

    def test_new_input(self):
        batch_predict(self.db)
        self.add_sample()
        self.assertEqual(batch_predict(self.db), 1)
        self.assertEqual(self.query('SELECT prediction FROM predictions WHERE id=31'), [('setosa',)])

    def test_scheduler(self):
        times = []
        counts = []
        def job():
            times.append(time.monotonic())
            counts.append(batch_predict(self.db))
            if len(times) == 1:
                self.add_sample()
        run_scheduler(interval_seconds=1, runs=2, job=job)
        self.assertEqual(counts, [30, 1])
        self.assertGreaterEqual(times[1] - times[0], 1)
        self.assertEqual(self.query('SELECT COUNT(*) FROM predictions'), [(31,)])


if __name__ == '__main__':
    unittest.main()
