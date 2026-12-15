from restaurant_manager.analytics import cpu_scores_sequential, generate_orders
from restaurant_manager.parallel import cpu_scores_processes, cpu_scores_threads, run_process_example, run_thread_example
from restaurant_manager.synchronization import demonstrate_synchronization


def test_thread_and_process_examples():
    assert len(run_thread_example()) == 3
    assert run_process_example(9) == 81


def test_thread_pool_matches_sequential():
    orders = generate_orders(5)
    assert cpu_scores_threads(orders, workers=2) == cpu_scores_sequential(orders)


def test_process_pool_matches_sequential():
    orders = generate_orders(5)
    assert cpu_scores_processes(orders, workers=2) == cpu_scores_sequential(orders)


def test_lock_protects_shared_counter():
    assert demonstrate_synchronization(tasks=10_000, workers=4) == 10_000
