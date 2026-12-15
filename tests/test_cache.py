from restaurant_manager.models import Dish
from restaurant_manager.services import (
    RestaurantService, cached_menu_statistics, get_cached_menu_statistics,
    get_cached_order_statistics,
)


def test_cache_hit_and_invalidation_after_price_change():
    service = RestaurantService()
    service.add_dish(Dish("Soup", "First courses", 100))
    first = get_cached_menu_statistics(service)
    second = get_cached_menu_statistics(service)
    assert first == second
    assert cached_menu_statistics.cache_info().hits >= 1
    old_version = service.version
    service.change_dish_price("Soup", 150)
    assert service.version > old_version
    assert get_cached_menu_statistics(service)["average_price"] == 150


def test_order_cache_invalidated_after_order_composition_change():
    service = RestaurantService()
    service.add_dish(Dish("Soup", "First courses", 100))
    service.create_order(1)
    service.add_dish_to_order(1, "Soup")
    assert get_cached_order_statistics(service)["revenue"] == 100
    service.add_dish_to_order(1, "Soup")
    assert get_cached_order_statistics(service)["revenue"] == 200
