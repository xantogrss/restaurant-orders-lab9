import pytest

from restaurant_manager.analytics import analyze_orders_numpy, analyze_orders_python, generate_orders


@pytest.mark.parametrize("size", [0, 1, 100])
def test_numpy_matches_python_baseline(size):
    orders = generate_orders(size)
    python_result = analyze_orders_python(orders)
    numpy_result = analyze_orders_numpy(orders)
    assert numpy_result["order_count"] == python_result["order_count"]
    assert numpy_result["line_count"] == python_result["line_count"]
    assert numpy_result["revenue"] == pytest.approx(python_result["revenue"])
    assert numpy_result["average_check"] == pytest.approx(python_result["average_check"])
    assert numpy_result["dish_counts"] == python_result["dish_counts"]
    assert numpy_result["category_revenue"] == pytest.approx(python_result["category_revenue"])
