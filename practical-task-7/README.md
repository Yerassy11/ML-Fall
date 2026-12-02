# Practical Task 7 — Batch Prediction Pipeline

## Overview
The project uses the Iris dataset and trains a separate StandardScaler + Logistic Regression pipeline for Practical Task 7. SQLite stores four numerical input features and predicted flower species. The batch script reads only unprocessed records, loads the saved StandardScaler + Logistic Regression model, predicts all selected rows together and writes results with UTC timestamps. The Python standard-library `sched` scheduler runs immediately and then every 300 seconds (5 minutes) after the previous run completes. Keep the scheduler process running for automatic execution.

## Project structure
- `train.py`: trains and saves an Iris classifier for Practical Task 7 (120 training and 30 test samples).
- `model.joblib`: saved trained model artifact.
- `init_db.py`: creates two tables and inserts the 30 held-out Iris feature rows (no target column).
- `iris.db`: SQLite database containing demonstration inputs and prediction results.
- `batch_predict.py`: reads unprocessed rows, loads model, predicts and stores results.
- `scheduler.py`: executes the batch job periodically.
- `add_input.py`: adds one example input to demonstrate new data arrival.
- `show_results.py`: displays database predictions and record counts.
- `test_pipeline.py`: automated verification, including two actual scheduled runs.
- `requirements.txt`: pinned ML dependencies for Python 3.13.

## Database schema

```sql
CREATE TABLE input_data (
    id INTEGER PRIMARY KEY,
    sepal_length REAL NOT NULL,
    sepal_width REAL NOT NULL,
    petal_length REAL NOT NULL,
    petal_width REAL NOT NULL
);
CREATE TABLE predictions (
    id INTEGER PRIMARY KEY REFERENCES input_data(id),
    prediction TEXT NOT NULL,
    prediction_timestamp TEXT NOT NULL
);
```
The ID links each prediction to the input row. The pipeline assumes immutable input rows and a fixed model version; previously predicted rows are skipped to prevent duplicates. Predictions are class names: setosa, versicolor or virginica.

## Setup (Windows PowerShell, in the project folder)

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe train.py
```

A populated demonstration database is included. To reproduce a fresh first run, delete only the supplied demo database (not a database containing data you need), then initialize it:

```powershell
Remove-Item iris.db
.\.venv\Scripts\python.exe init_db.py
.\.venv\Scripts\python.exe batch_predict.py
.\.venv\Scripts\python.exe show_results.py
```

Expected first run: 30 predictions; repeat the batch script and it reports `No new input data.` Initialization is idempotent. The saved model reaches 28/30 correct on the held-out test split (93.33% accuracy).

## Automatic scheduling

Start this command in terminal 1:

```powershell
.\.venv\Scripts\python.exe scheduler.py
```

The default interval is 300 seconds. In terminal 2, add a new input:

```powershell
.\.venv\Scripts\python.exe add_input.py
```

The next scheduled run predicts this row automatically. Use `show_results.py` in terminal 2 to verify the count and timestamp. Stop the scheduler with Ctrl+C. No external cron, server or Docker installation is required. The scheduler does not run while the process or machine is stopped.

For a short demonstration, stop the existing scheduler and use:

```powershell
.\.venv\Scripts\python.exe scheduler.py --interval-seconds 10
```

Add another row in terminal 2. Wait until the next scheduled run and check the results. This override does not change the default 5-minute interval.

## Automated tests

```powershell
.\.venv\Scripts\python.exe -m unittest -v test_pipeline
```

Tests use temporary databases and do not modify `iris.db`. They verify the database schema, seed data, predictions and timestamps, duplicate prevention, processing of newly added input, and two real scheduler executions with a one-second interval. The full 300-second wait is not needed for the automated tests.

## Submission
This task is stored in the existing ML-Fall repository, on the practical-task-7 branch, in the practical-task-7/ directory.

Stage and commit the Task 7 files in one or more logical commits. From the repository root, push the branch:

```powershell
git push -u origin practical-task-7
```

Submit the direct link to this folder on GitHub:

https://github.com/Yerassy11/ML-Fall/tree/practical-task-7/practical-task-7
