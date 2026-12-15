from __future__ import annotations

import json
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from time import perf_counter

from restaurant_manager.analytics import generate_orders
from restaurant_manager.models import Dish, Order


def save_orders_json(orders: list[Order], path: Path) -> None:
    payload = [
        {"number": order.number, "dishes": [
            {"name": d.name, "category": d.category, "price": d.price}
            for d in order.dishes
        ]}
        for order in orders
    ]
    path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")


def load_orders_file(path: Path) -> list[Order]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    return [
        Order(item["number"], [
            Dish(d["name"], d["category"], float(d["price"]))
            for d in item["dishes"]
        ])
        for item in payload
    ]


def load_files_sequential(paths: list[Path]) -> list[Order]:
    result: list[Order] = []
    for path in paths:
        result.extend(load_orders_file(path))
    return result


def load_files_threaded(paths: list[Path], workers: int = 4) -> list[Order]:
    result: list[Order] = []
    with ThreadPoolExecutor(max_workers=workers) as executor:
        for orders in executor.map(load_orders_file, paths):
            result.extend(orders)
    return result


def run_io_experiment(file_count: int = 8, orders_per_file: int = 1000) -> dict[str, float]:
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        paths = []
        for index in range(file_count):
            path = root / f"orders_{index}.json"
            save_orders_json(generate_orders(orders_per_file, seed=index), path)
            paths.append(path)
        start = perf_counter()
        sequential = load_files_sequential(paths)
        sequential_time = perf_counter() - start
        start = perf_counter()
        threaded = load_files_threaded(paths, workers=min(8, file_count))
        threaded_time = perf_counter() - start
        assert len(sequential) == len(threaded)
        return {"sequential_seconds": sequential_time, "threaded_seconds": threaded_time,
                "orders_loaded": float(len(threaded))}
if __name__ == "__main__":
    results = run_io_experiment()
    print("I/O experiment results:")
    print(f"Sequential loading: {results['sequential_seconds']:.6f} seconds")
    print(f"Threaded loading: {results['threaded_seconds']:.6f} seconds")
    print(f"Orders loaded: {int(results['orders_loaded'])}")