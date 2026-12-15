import pytest

from restaurant_manager.models import Dish
from restaurant_manager.services import RestaurantService


def test_create_order_add_dishes_and_calculate_total():
    service = RestaurantService()
    service.add_dish(Dish("Soup", "First courses", 100))
    service.add_dish(Dish("Tea", "Drinks", 30))
    service.create_order(1)
    service.add_dish_to_order(1, "Soup")
    service.add_dish_to_order(1, "Tea")
    assert service.order_total(1) == 130
    assert service.most_expensive_item(1).name == "Soup"


def test_average_order_value():
    service = RestaurantService()
    service.add_dish(Dish("Soup", "First courses", 100))
    service.create_order(1)
    service.add_dish_to_order(1, "Soup")
    service.create_order(2)
    assert service.average_order_value() == 50


def test_duplicate_order_and_invalid_dish():
    service = RestaurantService()
    service.create_order(1)
    with pytest.raises(ValueError):
        service.create_order(1)
    with pytest.raises(KeyError):
        service.add_dish_to_order(1, "Missing")


def test_negative_price_is_rejected():
    with pytest.raises(ValueError):
        Dish("Soup", "First courses", -1)
