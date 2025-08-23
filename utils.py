# utils.py
from typing import List, Callable, Any, Dict
from functools import wraps
from datetime import datetime
from models import Order, Client


def handle_errors(func: Callable) -> Callable:
    """Декоратор для обработки ошибок"""

    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError as e:
            print(f"Ошибка валидации: {e}")
            return None
        except Exception as e:
            print(f"Неожиданная ошибка в {func.__name__}: {e}")
            return None

    return wrapper


def get_sorter(key: str, reverse: bool = False) -> Callable:
    """Фабрика функций сортировки"""

    def sorter(items: List[Any]) -> List[Any]:
        try:
            return sorted(items, key=lambda x: getattr(x, key), reverse=reverse)
        except (AttributeError, TypeError):
            return sorted(items, key=lambda x: str(getattr(x, key, '')), reverse=reverse)

    return sorter


# Лямбда-выражения для фильтрации
filters = {
    'active_orders': lambda o: o.status.value in ['новый', 'в обработке'],
    'high_value': lambda o: o.total_amount > 10000,
    'recent': lambda o: (datetime.now() - o.order_date).days < 7,
    'has_email': lambda c: bool(c.email and '@' in c.email)
}


def quick_sort_orders(orders: List[Order], key: str = 'order_date', reverse: bool = False) -> List[Order]:
    """Быстрая сортировка заказов (рекурсия)"""
    if len(orders) <= 1:
        return orders

    pivot = orders[len(orders) // 2]
    pivot_value = getattr(pivot, key)

    left = []
    middle = []
    right = []

    for order in orders:
        order_value = getattr(order, key)
        if order_value < pivot_value:
            left.append(order)
        elif order_value == pivot_value:
            middle.append(order)
        else:
            right.append(order)

    if reverse:
        return quick_sort_orders(right, key, reverse) + middle + quick_sort_orders(left, key, reverse)
    else:
        return quick_sort_orders(left, key, reverse) + middle + quick_sort_orders(right, key, reverse)


def validate_email(email: str) -> bool:
    """Валидация email с регулярным выражением"""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email)) if email else True


def validate_phone(phone: str) -> bool:
    """Валидация телефона с регулярным выражением"""
    import re
    pattern = r'^(\+7|8)[\s-]?\(?\d{3}\)?[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}$'
    return bool(re.match(pattern, phone)) if phone else True