from __future__ import annotations

import random
from collections import Counter, defaultdict
from typing import Iterable

import numpy as np

from restaurant_manager.models import Dish, Order

DISHES = (
    ("Borshch", "First courses", 120.0),
    ("Chicken soup", "First courses", 105.0),
    ("Chicken Kyiv", "Main courses", 240.0),
    ("Grilled salmon", "Main courses", 310.0),
    ("Caesar salad", "Salads", 185.0),
    ("Greek salad", "Salads", 160.0),
    ("Cheesecake", "Desserts", 110.0),
    ("Napoleon cake", "Desserts", 125.0),
    ("Uzvar", "Drinks", 55.0),
    ("Lemonade", "Drinks", 65.0),
)


def generate_orders(count: int, seed: int = 42) -> list[Order]:
    """Generate reproducible restaurant orders with one to five dishes each."""
    if count < 0:
        raise ValueError("count cannot be negative")
    rng = random.Random(seed)
    orders: list[Order] = []
    for number in range(1, count + 1):
        order = Order(number)
        for _ in range(rng.randint(1, 5)):
            name, category, price = rng.choice(DISHES)
            order.add_dish(Dish(name, category, price))
        orders.append(order)
    return orders


def order_total(order: Order) -> float:
    return sum(dish.price for dish in order.dishes)


def analyze_orders_python(orders: Iterable[Order]) -> dict[str, object]:
    """Baseline: sequential Python loops over the order history."""
    order_count = 0
    revenue = 0.0
    line_count = 0
    dish_counts: Counter[str] = Counter()
    category_revenue: defaultdict[str, float] = defaultdict(float)
    highest_price = -1.0
    most_expensive: str | None = None
    totals: list[float] = []

    for order in orders:
        order_count += 1
        total = 0.0
        for dish in order.dishes:
            total += dish.price
            line_count += 1
            dish_counts[dish.name] += 1
            category_revenue[dish.category] += dish.price
            if dish.price > highest_price:
                highest_price = dish.price
                most_expensive = dish.name
        totals.append(total)
        revenue += total

    return {
        "order_count": order_count,
        "line_count": line_count,
        "revenue": revenue,
        "average_check": revenue / order_count if order_count else 0.0,
        "most_expensive_dish": most_expensive,
        "most_expensive_price": max((d.price for o in orders for d in o.dishes), default=0.0)
            if isinstance(orders, list) else max(highest_price, 0.0),
        "most_popular_dish": dish_counts.most_common(1)[0][0] if dish_counts else None,
        "dish_counts": dict(dish_counts),
        "category_revenue": dict(category_revenue),
        "minimum_order": min(totals, default=0.0),
        "maximum_order": max(totals, default=0.0),
    }


def _flatten(orders: Iterable[Order]) -> tuple[np.ndarray, list[str], list[str], np.ndarray]:
    price_values: list[float] = []
    names: list[str] = []
    categories: list[str] = []
    order_totals: list[float] = []
    for order in orders:
        total = 0.0
        for dish in order.dishes:
            price_values.append(dish.price)
            names.append(dish.name)
            categories.append(dish.category)
            total += dish.price
        order_totals.append(total)
    return np.asarray(price_values, dtype=np.float64), names, categories, np.asarray(order_totals, dtype=np.float64)


def analyze_orders_numpy(orders: list[Order]) -> dict[str, object]:
    """Vectorized numeric analytics; Counter is used only for categorical frequencies."""
    prices, names, categories, totals = _flatten(orders)
    dish_counts = dict(Counter(names))
    category_revenue: defaultdict[str, float] = defaultdict(float)
    if len(prices):
        category_array = np.asarray(categories)
        for category in np.unique(category_array):
            category_revenue[str(category)] = float(prices[category_array == category].sum())
        max_index = int(np.argmax(prices))
        most_expensive = names[max_index]
        max_price = float(prices[max_index])
    else:
        most_expensive = None
        max_price = 0.0
    return {
        "order_count": len(orders),
        "line_count": len(prices),
        "revenue": float(prices.sum()),
        "average_check": float(totals.mean()) if len(totals) else 0.0,
        "most_expensive_dish": most_expensive,
        "most_expensive_price": max_price,
        "most_popular_dish": Counter(names).most_common(1)[0][0] if names else None,
        "dish_counts": dish_counts,
        "category_revenue": dict(category_revenue),
        "minimum_order": float(totals.min()) if len(totals) else 0.0,
        "maximum_order": float(totals.max()) if len(totals) else 0.0,
        "price_std": float(prices.std()) if len(prices) else 0.0,
    }


def cpu_bound_order_score(order: Order) -> float:
    """Deliberately CPU-heavy, deterministic calculation for parallelism experiments."""
    import math
    value = order_total(order) + 1.0
    for _ in range(120):
        value = math.sqrt(value + 1.0) + math.sin(value) ** 2 + math.cos(value) ** 2
    return value


def cpu_scores_sequential(orders: list[Order]) -> list[float]:
    return [cpu_bound_order_score(order) for order in orders]


def partitioned_revenue(orders: list[Order]) -> float:
    """Picklable process worker: calculate one independent batch's revenue."""
    return sum(order_total(order) for order in orders)
