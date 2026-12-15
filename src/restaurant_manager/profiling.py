from __future__ import annotations

import cProfile
import pstats
import tracemalloc
from pathlib import Path
from time import perf_counter

from restaurant_manager.analytics import analyze_orders_python, generate_orders


def run_profile(data_size: int = 100_000, output_dir: str = "benchmarks/results") -> dict[str, float]:
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    orders = generate_orders(data_size)

    profiler = cProfile.Profile()
    profiler.enable()
    start = perf_counter()
    result = analyze_orders_python(orders)
    elapsed = perf_counter() - start
    profiler.disable()

    profile_path = output / "restaurant_profile.prof"
    profiler.dump_stats(str(profile_path))
    stats = pstats.Stats(profiler).sort_stats("cumulative")
    stats_path = output / "cprofile_report.txt"
    with stats_path.open("w", encoding="utf-8") as stream:
        stats.stream = stream
        stats.print_stats(25)

    tracemalloc.start()
    memory_result = analyze_orders_python(orders)
    current, peak = tracemalloc.get_traced_memory()
    snapshot = tracemalloc.take_snapshot()
    top_stats = snapshot.statistics("lineno")
    memory_path = output / "tracemalloc_report.txt"
    with memory_path.open("w", encoding="utf-8") as stream:
        stream.write(f"Current memory: {current / 1024 / 1024:.3f} MB\n")
        stream.write(f"Peak memory: {peak / 1024 / 1024:.3f} MB\n")
        stream.write("Top allocation lines:\n")
        for stat in top_stats[:10]:
            stream.write(f"{stat}\n")
    tracemalloc.stop()

    return {"elapsed_seconds": elapsed, "orders": float(result["order_count"]),
            "current_mb": current / 1024 / 1024, "peak_mb": peak / 1024 / 1024}


if __name__ == "__main__":
    print(run_profile())
