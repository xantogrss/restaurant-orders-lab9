from restaurant_manager.main import create_initial_order
from restaurant_manager.models import Dish, Order
from restaurant_manager.services import (
    calculate_average_dish_price, calculate_order_total, find_most_expensive_dish,
)


def test_lab01_order_id_constructor_and_alias():
    order = Order(id=7)
    assert order.id == 7
    assert order.number == 7


def test_lab01_original_calculation_functions():
    order = Order(id=2, dishes=[
        Dish("Soup", "First", 100.0), Dish("Tea", "Drink", 50.0)
    ])
    assert calculate_order_total(order) == 150.0
    assert find_most_expensive_dish(order).name == "Soup"
    assert calculate_average_dish_price(order) == 75.0


def test_lab01_sample_order_is_preserved():
    order = create_initial_order()
    assert order.id == 1
    assert [dish.name for dish in order.dishes] == [
        "Піца Маргарита", "Борщ український", "Лимонад"
    ]
    assert calculate_order_total(order) == 415.0
