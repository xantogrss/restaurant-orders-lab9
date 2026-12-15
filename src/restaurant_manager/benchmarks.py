from __future__ import annotations

import argparse
import csv
import statistics
from pathlib import Path
from time import perf_counter

from restaurant_manager.analytics import (
    analyze_orders_numpy, analyze_orders_python, cpu_scores_sequential, generate_orders
)
from restaurant_manager.parallel import cpu_scores_processes, cpu_scores_threads, revenue_processes


def _measure(function, repeats: int) -> tuple[float, list[float], object]:
    values = []
    result = None
    for _ in range(repeats):
        start = perf_counter()
        result = function()
        values.append(perf_counter() - start)
    return statistics.mean(values), values, result


def _peak_memory(function) -> float:
    import tracemalloc
    tracemalloc.start()
    function()
    _current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return peak / 1024 / 1024


def _same_float(left: float, right: float) -> bool:
    return abs(left - right) <= max(1e-7, abs(left) * 1e-9)


def run_benchmarks(sizes: list[int], repeats: int, workers_list: list[int], output_dir: str) -> list[dict]:
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    rows: list[dict] = []

    for size in sizes:
        orders = generate_orders(size, seed=42)
        baseline_mean, baseline_runs, baseline = _measure(lambda: analyze_orders_python(orders), repeats)
        numpy_mean, numpy_runs, numpy_result = _measure(lambda: analyze_orders_numpy(orders), repeats)
        assert _same_float(float(baseline["revenue"]), float(numpy_result["revenue"]))
        assert _same_float(float(baseline["average_check"]), float(numpy_result["average_check"]))
        assert baseline["dish_counts"] == numpy_result["dish_counts"]

        methods = [
            ("Sequential", 1, baseline_mean, baseline_runs,
             _peak_memory(lambda: analyze_orders_python(orders))),
            ("NumPy", 0, numpy_mean, numpy_runs,
             _peak_memory(lambda: analyze_orders_numpy(orders))),
        ]

        # CPU-bound workload: all executor variants run the same deterministic function.
        # Limit the CPU-heavy workload to at most 20,000 orders to keep the full matrix practical.
        cpu_orders = orders[:min(size, 20_000)]
        seq_cpu_mean, seq_cpu_runs, seq_cpu_result = _measure(lambda: cpu_scores_sequential(cpu_orders), repeats)
        methods.append(("CPU Sequential", 1, seq_cpu_mean, seq_cpu_runs,
                        _peak_memory(lambda: cpu_scores_sequential(cpu_orders))))

        for workers in workers_list:
            thread_mean, thread_runs, thread_result = _measure(
                lambda w=workers: cpu_scores_threads(cpu_orders, workers=w), repeats)
            assert len(thread_result) == len(seq_cpu_result)
            assert all(_same_float(a, b) for a, b in zip(thread_result, seq_cpu_result))
            methods.append(("ThreadPoolExecutor", workers, thread_mean, thread_runs,
                            _peak_memory(lambda w=workers: cpu_scores_threads(cpu_orders, workers=w))))

            process_mean, process_runs, process_result = _measure(
                lambda w=workers: cpu_scores_processes(cpu_orders, workers=w), repeats)
            assert len(process_result) == len(seq_cpu_result)
            assert all(_same_float(a, b) for a, b in zip(process_result, seq_cpu_result))
            methods.append(("ProcessPoolExecutor", workers, process_mean, process_runs,
                            _peak_memory(lambda w=workers: cpu_scores_processes(cpu_orders, workers=w))))

        for name, workers, average, run_values, peak_mb in methods:
            baseline_for_speedup = seq_cpu_mean if name != "NumPy" and name != "Sequential" else baseline_mean
            rows.append({
                "dataset_size": size, "method": name, "workers": workers,
                "run_times_seconds": ";".join(f"{value:.6f}" for value in run_values),
                "mean_seconds": f"{average:.6f}", "peak_memory_mb": f"{peak_mb:.3f}",
                "speedup": f"{(baseline_for_speedup / average):.4f}" if average else "0",
            })
        print(f"Completed dataset={size:,}: baseline={baseline_mean:.4f}s, NumPy={numpy_mean:.4f}s, "
              f"CPU sequential={seq_cpu_mean:.4f}s")

    csv_path = output / "benchmark_results.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    try:
        import matplotlib.pyplot as plt
        for size in sizes:
            selected = [row for row in rows if row["dataset_size"] == size]
            labels = [f'{r["method"]} ({r["workers"]})' for r in selected]
            times = [float(r["mean_seconds"]) for r in selected]
            plt.figure(figsize=(12, 6))
            plt.bar(labels, times)
            plt.xticks(rotation=35, ha="right")
            plt.ylabel("Mean execution time (seconds)")
            plt.title(f"Execution time — {size:,} orders")
            plt.tight_layout()
            plt.savefig(output / f"execution_time_{size}.png")
            plt.close()
            speedups = [float(r["speedup"]) for r in selected]
            plt.figure(figsize=(12, 6))
            plt.bar(labels, speedups)
            plt.xticks(rotation=35, ha="right")
            plt.ylabel("Speedup")
            plt.title(f"Speedup — {size:,} orders")
            plt.tight_layout()
            plt.savefig(output / f"speedup_{size}.png")
            plt.close()
    except ImportError:
        print("matplotlib is not installed; CSV was saved, charts skipped.")

    print(f"CSV saved: {csv_path}")
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark restaurant order analytics.")
    parser.add_argument("--sizes", nargs="+", type=int, default=[10_000])
    parser.add_argument("--repeats", type=int, default=5)
    parser.add_argument("--workers", nargs="+", type=int, default=[1, 2, 4, 8])
    parser.add_argument("--output", default="benchmarks/results")
    args = parser.parse_args()
    if args.repeats < 1 or any(size < 1 for size in args.sizes) or any(w < 1 for w in args.workers):
        parser.error("sizes, repeats and workers must be positive")
    run_benchmarks(args.sizes, args.repeats, args.workers, args.output)


if __name__ == "__main__":
    main()
