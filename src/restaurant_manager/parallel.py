from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from multiprocessing import Process
from threading import Thread
from typing import Callable

from restaurant_manager.analytics import cpu_bound_order_score, partitioned_revenue
from restaurant_manager.models import Order


def run_thread_example() -> list[str]:
    messages: list[str] = []
    def worker(label: str) -> None:
        messages.append(f"Worker {label} completed")
    threads = [Thread(target=worker, args=(label,)) for label in ("A", "B", "C")]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return messages


def run_process_example(number: int = 10) -> int:
    """A small multiprocessing.Process demonstration; worker result is returned via queue."""
    from multiprocessing import Queue
    queue = Queue()
    def_worker = _square_for_process
    process = Process(target=def_worker, args=(number, queue))
    process.start()
    process.join()
    if process.exitcode != 0:
        raise RuntimeError("Child process failed")
    return queue.get()


def _square_for_process(number: int, queue) -> None:
    queue.put(number * number)


def cpu_scores_threads(orders: list[Order], workers: int = 4) -> list[float]:
    with ThreadPoolExecutor(max_workers=workers) as executor:
        return list(executor.map(cpu_bound_order_score, orders))


def cpu_scores_processes(orders: list[Order], workers: int = 4, chunksize: int = 100) -> list[float]:
    with ProcessPoolExecutor(max_workers=workers) as executor:
        return list(executor.map(cpu_bound_order_score, orders, chunksize=chunksize))


def revenue_processes(orders: list[Order], workers: int = 4) -> float:
    if not orders:
        return 0.0
    batch_size = max(1, (len(orders) + workers - 1) // workers)
    batches = [orders[i:i + batch_size] for i in range(0, len(orders), batch_size)]
    with ProcessPoolExecutor(max_workers=workers) as executor:
        return sum(executor.map(partitioned_revenue, batches))
