# Restaurant Orders — Lab 09 (Variant 11)

Python project for **Лабораторна робота №9: Паралельність, багатопроцесність та оптимізація**.
Domain: restaurant order accounting. This Lab 09 project extends the supplied Lab 01, Variant 11 project. It preserves the original `Dish` / `Order(id=...)` model, Ukrainian sample order, interactive console menu (`python -m restaurant_manager.main`) and the original calculation functions, while adding the Lab 09 analytics and performance experiments. The `Order.number` property is a compatibility alias for `Order.id`.

## Implemented domain functionality

- Create orders and add dishes to them.
- Calculate an order total and find its most expensive line item.
- Calculate the average order value.
- Analyze a large order history: total revenue, average check, most expensive and most popular dishes, category statistics.
- JSON persistence and sequential / threaded loading of several order files.

## Lab 09 checklist

- Baseline sequential analytics and repeatable benchmarks (`perf_counter`, `timeit`).
- Profiling (`cProfile`) and memory analysis (`tracemalloc`).
- CPU-bound comparison: sequential Python, `ThreadPoolExecutor`, `ProcessPoolExecutor`, NumPy.
- I/O-bound import: sequential file loading and `ThreadPoolExecutor`.
- `threading.Thread`, `Lock` synchronization example, and race-free shared counter.
- Versioned `lru_cache` for menu/order analytics; invalidation after changing a dish price or order composition.
- Result correctness checks, worker scaling (1, 2, 4, 8), CSV benchmark output and charts.
- Pytest tests.

## Requirements

- Python 3.10+
- NumPy
- pytest (for tests)

## Run in Visual Studio Code

Open this folder in VS Code. In the integrated terminal:

### Windows PowerShell

```powershell
py -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
pytest
python -m restaurant_manager
```

If PowerShell blocks activation, run this once in the current terminal:
`Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`
Then activate the environment again.

### Windows Command Prompt

```bat
py -m venv .venv
.venv\\Scripts\\activate.bat
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
pytest
python -m restaurant_manager
```

## Performance experiments

A quick run (10,000 orders, 3 repeats):

```bash
python -m restaurant_manager.benchmarks --sizes 10000 --repeats 3 --workers 1 2 4
```

The complete experiment prescribed by the method (10,000 / 100,000 / 1,000,000 records; workers 1 / 2 / 4 / 8; 5 repeats):

```bash
python -m restaurant_manager.benchmarks --sizes 10000 100000 1000000 --repeats 5 --workers 1 2 4 8
```

Results are saved to `benchmarks/results/benchmark_results.csv`. Charts are saved there as PNG files.
The complete run can take several minutes, depending on CPU and memory.

Run profiling and memory analysis:

```bash
python -m restaurant_manager.profiling
```

Run the I/O import comparison:

```bash
python -m restaurant_manager.io_experiment
```

Run the synchronization demonstration:

```bash
python -m restaurant_manager.synchronization
```

## Project structure

```text
restaurant_orders_lab09/
├── pyproject.toml
├── README.md
├── .gitignore
├── src/
│   └── restaurant_manager/
│       ├── __init__.py
│       ├── __main__.py
│       ├── main.py              # Original Lab 01 interactive menu
│       ├── models.py
│       ├── services.py
│       ├── analytics.py
│       ├── parallel.py
│       ├── profiling.py
│       ├── synchronization.py
│       ├── io_experiment.py
│       └── benchmarks.py
├── tests/
│   ├── test_models_services.py
│   ├── test_analytics.py
│   ├── test_parallel.py
│   └── test_cache.py
├── data/
│   └── sample_orders.json
├── benchmarks/
│   └── results/
└── reports/
    └── REPORT_TEMPLATE.md
```

## Important note about measurements

Benchmark values are hardware- and environment-dependent. Do not copy example values into a report. Run the commands on your computer and use the generated CSV, profiling output and screenshots as your measured evidence. `ProcessPoolExecutor` may be slower for small datasets because of process startup and serialization overhead.

## GitHub

After extracting the ZIP, initialize Git in this project folder and connect it to a new empty GitHub repository:

```bash
git init
git add .
git commit -m "Add restaurant orders project and Lab 09 baseline"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/restaurant-orders-lab09.git
git push -u origin main
```

Replace the URL with the HTTPS URL copied from your own GitHub repository. Detailed step-by-step GitHub instructions will be provided separately.
