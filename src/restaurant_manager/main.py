from restaurant_manager.models import Dish, Order
from restaurant_manager.services import (
    calculate_average_dish_price,
    calculate_order_total,
    find_most_expensive_dish,
)


def create_initial_order() -> Order:
    """Створює тестове замовлення із початковими стравами (Lab 01)."""
    order = Order(id=1)
    order.add_dish(Dish(name="Піца Маргарита", category="Піца", price=210.0))
    order.add_dish(Dish(name="Борщ український", category="Перші страви", price=140.0))
    order.add_dish(Dish(name="Лимонад", category="Напої", price=65.0))
    return order


def print_order_details(order: Order) -> None:
    print(f"\n--- Замовлення №{order.id} ---")
    if not order.dishes:
        print("Замовлення порожнє.")
        return
    for idx, dish in enumerate(order.dishes, 1):
        print(f"{idx}. {dish.name:25} | {dish.category:15} | {dish.price:8.2f} грн")


def print_menu() -> None:
    print("\n=== Меню керування замовленням ===")
    print("1. Переглянути замовлення")
    print("2. Додати страву")
    print("3. Показати загальну суму")
    print("4. Показати найдорожчу страву")
    print("5. Показати середню вартість страви")
    print("6. Вийти")


def run_menu(order: Order) -> None:
    while True:
        print_menu()
        choice = input("Оберіть пункт (1-6): ").strip()
        if choice == "1":
            print_order_details(order)
        elif choice == "2":
            name = input("Введіть назву страви: ").strip()
            category = input("Введіть категорію: ").strip()
            try:
                price = float(input("Введіть ціну (грн): ").strip())
                if price <= 0:
                    print("Ціна повинна бути більше нуля!")
                    continue
                order.add_dish(Dish(name=name, category=category, price=price))
                print(f"Страва '{name}' успішно додана!")
            except ValueError:
                print("Помилка! Введіть коректне числове значення для ціни.")
        elif choice == "3":
            print(f"\nЗагальна сума замовлення: {calculate_order_total(order):.2f} грн")
        elif choice == "4":
            best = find_most_expensive_dish(order)
            print(f"\nНайдорожча страва: {best.name} ({best.price:.2f} грн)" if best else "\nЗамовлення порожнє.")
        elif choice == "5":
            print(f"\nСередня вартість страви: {calculate_average_dish_price(order):.2f} грн")
        elif choice == "6":
            print("\nДякуємо за використання програми! До побачення.")
            break
        else:
            print("\nНекоректний вибір. Спробуйте ще раз.")


def main() -> None:
    run_menu(create_initial_order())


if __name__ == "__main__":
    main()
