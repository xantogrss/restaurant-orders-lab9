from __future__ import annotations

from functools import lru_cache
from typing import Iterable

from restaurant_manager.models import Dish, Order


class RestaurantService:
    """Business operations for the restaurant menu and orders."""

    def __init__(self) -> None:
        self.menu: dict[str, Dish] = {}
        self.orders: dict[int, Order] = {}
        self._version = 0

    @property
    def version(self) -> int:
        return self._version

    def add_dish(self, dish: Dish) -> None:
        self.menu[dish.name] = dish
        self._invalidate()

    def change_dish_price(self, dish_name: str, new_price: float) -> None:
        if dish_name not in self.menu:
            raise KeyError(f"Unknown dish: {dish_name}")
        if new_price < 0:
            raise ValueError("Dish price cannot be negative.")
        old = self.menu[dish_name]
        self.menu[dish_name] = Dish(old.name, old.category, float(new_price))
        self._invalidate()

    def create_order(self, number: int) -> Order:
        if number in self.orders:
            raise ValueError(f"Order {number} already exists.")
        order = Order(number)
        self.orders[number] = order
        self._invalidate()
        return order

    def add_dish_to_order(self, order_number: int, dish_name: str) -> None:
        if order_number not in self.orders:
            raise KeyError(f"Unknown order: {order_number}")
        if dish_name not in self.menu:
            raise KeyError(f"Unknown dish: {dish_name}")
        self.orders[order_number].add_dish(self.menu[dish_name])
        self._invalidate()

    def order_total(self, order_number: int) -> float:
        if order_number not in self.orders:
            raise KeyError(f"Unknown order: {order_number}")
        return sum(d.price for d in self.orders[order_number].dishes)

    def most_expensive_item(self, order_number: int) -> Dish | None:
        if order_number not in self.orders:
            raise KeyError(f"Unknown order: {order_number}")
        dishes = self.orders[order_number].dishes
        return max(dishes, key=lambda d: d.price, default=None)

    def average_order_value(self) -> float:
        if not self.orders:
            return 0.0
        return sum(self.order_total(n) for n in self.orders) / len(self.orders)

    def _invalidate(self) -> None:
        self._version += 1
        cached_menu_statistics.cache_clear()
        cached_order_statistics.cache_clear()


@lru_cache(maxsize=128)
def cached_menu_statistics(version: int, menu_snapshot: tuple[tuple[str, str, float], ...]) -> dict:
    """Cached category counts and average menu price; version is part of the cache key."""
    counts: dict[str, int] = {}
    prices: list[float] = []
    for _name, category, price in menu_snapshot:
        counts[category] = counts.get(category, 0) + 1
        prices.append(price)
    return {
        "dish_count": len(menu_snapshot),
        "category_counts": counts,
        "average_price": sum(prices) / len(prices) if prices else 0.0,
    }


@lru_cache(maxsize=128)
def cached_order_statistics(version: int, order_snapshot: tuple[tuple[int, tuple[tuple[str, str, float], ...]], ...]) -> dict:
    """Cached order totals and revenue for an immutable snapshot."""
    totals = tuple(sum(price for _name, _category, price in dishes) for _number, dishes in order_snapshot)
    return {
        "order_count": len(totals),
        "revenue": sum(totals),
        "average_check": sum(totals) / len(totals) if totals else 0.0,
    }


def menu_snapshot(service: RestaurantService) -> tuple[tuple[str, str, float], ...]:
    return tuple(sorted((d.name, d.category, d.price) for d in service.menu.values()))


def order_snapshot(service: RestaurantService) -> tuple[tuple[int, tuple[tuple[str, str, float], ...]], ...]:
    return tuple(sorted(
        (number, tuple((d.name, d.category, d.price) for d in order.dishes))
        for number, order in service.orders.items()
    ))


def get_cached_menu_statistics(service: RestaurantService) -> dict:
    return cached_menu_statistics(service.version, menu_snapshot(service))


def get_cached_order_statistics(service: RestaurantService) -> dict:
    return cached_order_statistics(service.version, order_snapshot(service))


def build_sample_service() -> RestaurantService:
    service = RestaurantService()
    for dish in (
        Dish("Borshch", "First courses", 120.0),
        Dish("Chicken Kyiv", "Main courses", 240.0),
        Dish("Caesar salad", "Salads", 185.0),
        Dish("Cheesecake", "Desserts", 110.0),
        Dish("Uzvar", "Drinks", 55.0),
    ):
        service.add_dish(dish)
    service.create_order(1001)
    service.add_dish_to_order(1001, "Borshch")
    service.add_dish_to_order(1001, "Chicken Kyiv")
    service.create_order(1002)
    service.add_dish_to_order(1002, "Caesar salad")
    service.add_dish_to_order(1002, "Cheesecake")
    return service


# Backward-compatible Lab 01 functions. The original public API is preserved.
def calculate_order_total(order: Order) -> float:
    """Обчислює загальну суму замовлення (API лабораторної №1)."""
    return sum(dish.price for dish in order.dishes)


def find_most_expensive_dish(order: Order) -> Dish | None:
    """Знаходить найдорожчу страву (API лабораторної №1)."""
    return max(order.dishes, key=lambda dish: dish.price, default=None)


def calculate_average_dish_price(order: Order) -> float:
    """Обчислює середню вартість страви в одному замовленні (API Lab 01)."""
    if not order.dishes:
        return 0.0
    return calculate_order_total(order) / len(order.dishes)
