from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable


@dataclass(frozen=True, slots=True)
class Dish:
    """A menu item with a name, category and non-negative price."""

    name: str
    category: str
    price: float

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("Dish name cannot be empty.")
        if not self.category.strip():
            raise ValueError("Dish category cannot be empty.")
        if self.price < 0:
            raise ValueError("Dish price cannot be negative.")


@dataclass(slots=True)
class Order:
    """An order identified by a number and containing menu dishes."""

    id: int
    dishes: list[Dish] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.id <= 0:
            raise ValueError("Order number must be positive.")

    @property
    def number(self) -> int:
        """Compatibility alias used by Lab 09 analytics and serialization."""
        return self.id

    def add_dish(self, dish: Dish) -> None:
        self.dishes.append(dish)

    def add_dishes(self, dishes: Iterable[Dish]) -> None:
        self.dishes.extend(dishes)
