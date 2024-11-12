"""Micro-benchmark: TaskStorage.list() at varying task counts."""

import tempfile
import time
from pathlib import Path

from taskflow.models import Priority, Status
from taskflow.storage import TaskStorage

SIZES = [100, 500, 1_000, 5_000]
ROUNDS = 20


def populate(store, n):
    prios = list(Priority)
    stats = list(Status)
    for i in range(n):
        t = store.add(f"Benchmark task {i:05d}", priority=prios[i % len(prios)])
        if i % 3 == 0:
            store.update(t.id, status=stats[i % len(stats)])


def avg_ms(fn, rounds=ROUNDS):
    t0 = time.perf_counter()
    for _ in range(rounds):
        fn()
    return (time.perf_counter() - t0) / rounds * 1000


def main():
    for n in SIZES:
        with tempfile.TemporaryDirectory() as d:
            store = TaskStorage(db_path=Path(d) / "bench.db")
            populate(store, n)
            print(f"\n── n={n:,} tasks ──")
            for label, fn in [
                ("list()", lambda: store.list()),
                ("list(status=TODO)", lambda: store.list(status=Status.TODO)),
                ("list(status+priority)", lambda: store.list(status=Status.TODO, priority=Priority.HIGH)),
            ]:
                ms = avg_ms(fn)
                print(f"  {label:<35} {ms:6.2f}ms")


if __name__ == "__main__":
    main()
