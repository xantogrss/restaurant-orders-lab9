from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from threading import Lock, Thread


class SafeProcessedCounter:
    """Shared mutable state protected by a Lock."""

    def __init__(self) -> None:
        self.value = 0
        self._lock = Lock()

    def increment(self) -> None:
        with self._lock:
            self.value += 1


def demonstrate_synchronization(tasks: int = 100_000, workers: int = 8) -> int:
    counter = SafeProcessedCounter()
    def worker(amount: int) -> None:
        for _ in range(amount):
            counter.increment()
    per_worker = tasks // workers
    remainder = tasks % workers
    threads = [
        Thread(target=worker, args=(per_worker + (1 if i < remainder else 0),))
        for i in range(workers)
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return counter.value


def demonstrate_executor_synchronization(tasks: int = 10_000, workers: int = 4) -> int:
    counter = SafeProcessedCounter()
    def worker(amount: int) -> None:
        for _ in range(amount):
            counter.increment()
    per_worker = tasks // workers
    with ThreadPoolExecutor(max_workers=workers) as executor:
        list(executor.map(worker, [per_worker] * workers))
    return counter.value
if __name__ == "__main__":
    result_threads = demonstrate_synchronization()
    result_executor = demonstrate_executor_synchronization()

    print("Synchronization experiment results:")
    print(f"Thread counter: {result_threads}")
    print(f"ThreadPoolExecutor counter: {result_executor}")
    print("Expected thread counter: 100000")
    print("Expected executor counter: 10000")