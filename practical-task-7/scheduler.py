import argparse
import sched
import time

from batch_predict import batch_predict


def run_scheduler(interval_seconds=300, runs=None, job=batch_predict):
    if interval_seconds <= 0 or (runs is not None and runs <= 0):
        raise ValueError('Interval and run count must be positive.')
    scheduler = sched.scheduler(time.monotonic, time.sleep)
    completed = 0

    def run_job():
        nonlocal completed
        completed += 1
        print(f'Batch run #{completed}', flush=True)
        try:
            job()
        except Exception as exc:
            print(f'Batch failed: {exc}', flush=True)
        if runs is None or completed < runs:
            scheduler.enter(interval_seconds, 1, run_job)

    print(f'Scheduler started; interval: {interval_seconds} seconds.', flush=True)
    scheduler.enter(0, 1, run_job)
    scheduler.run()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Run batch predictions periodically.')
    parser.add_argument('--interval-seconds', type=int, default=300)
    parser.add_argument('--runs', type=int, default=None,
                        help='Optional number of runs for a short demonstration.')
    args = parser.parse_args()
    try:
        run_scheduler(args.interval_seconds, args.runs)
    except KeyboardInterrupt:
        print('\nScheduler stopped.')
