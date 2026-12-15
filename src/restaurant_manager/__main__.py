from restaurant_manager.services import (
    build_sample_service, get_cached_menu_statistics, get_cached_order_statistics
)


def main() -> None:
    service = build_sample_service()
    print("RESTAURANT ORDER MANAGEMENT")
    for number in service.orders:
        expensive = service.most_expensive_item(number)
        print(f"Order #{number}: {service.order_total(number):.2f} UAH")
        print(f"  Most expensive item: {expensive.name if expensive else '—'}")
    print(f"Average order value: {service.average_order_value():.2f} UAH")
    print("Menu statistics:", get_cached_menu_statistics(service))
    print("Order statistics:", get_cached_order_statistics(service))
    print("\nRun `python -m restaurant_manager.benchmarks --help` for performance experiments.")


if __name__ == "__main__":
    main()
