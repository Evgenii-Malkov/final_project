# models.py
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional, Dict, Any
import re
from enum import Enum


class Entity(ABC):
    """Абстрактный базовый класс для всех сущностей"""

    @abstractmethod
    def validate(self) -> bool:
        pass

    @abstractmethod
    def to_dict(self) -> Dict[str, Any]:
        pass

    @classmethod
    @abstractmethod
    def from_dict(cls, data: Dict[str, Any]):
        pass


class OrderStatus(Enum):
    NEW = "новый"
    PROCESSING = "в обработке"
    COMPLETED = "выполнен"
    CANCELLED = "отменен"


@dataclass
class Client(Entity):
    id: Optional[int] = None
    name: str = ""
    email: str = ""
    phone: str = ""
    address: str = ""
    registration_date: datetime = field(default_factory=datetime.now)

    def get_formatted_date(self) -> str:
        """Безопасное форматирование даты в строку"""
        if isinstance(self.registration_date, datetime):
            return self.registration_date.strftime('%d.%m.%Y')
        elif isinstance(self.registration_date, str):
            try:
                dt = datetime.fromisoformat(self.registration_date)
                return dt.strftime('%d.%m.%Y')
            except (ValueError, TypeError):
                return "Неизвестная дата"
        return "Неизвестная дата"

    def validate(self) -> bool:
        """Проверка валидности данных клиента с помощью регулярных выражений"""
        if not self.name.strip():
            raise ValueError("Имя клиента не может быть пустым")

        # Проверка email с регулярным выражением
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if self.email and not re.match(email_pattern, self.email):
            raise ValueError("Неверный формат email")

        # Проверка телефона с регулярным выражением
        phone_pattern = r'^(\+7|8)[\s-]?\(?\d{3}\)?[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}$'
        if self.phone and not re.match(phone_pattern, self.phone):
            raise ValueError("Неверный формат телефона")

        return True

    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'phone': self.phone,
            'address': self.address,
            'registration_date': self.registration_date.isoformat()
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        return cls(
            id=data.get('id'),
            name=data['name'],
            email=data.get('email', ''),
            phone=data.get('phone', ''),
            address=data.get('address', ''),
            registration_date=datetime.fromisoformat(data['registration_date'])
            if 'registration_date' in data else datetime.now()
        )


@dataclass
class Product(Entity):
    id: Optional[int] = None
    name: str = ""
    price: float = 0.0
    category: str = ""
    in_stock: int = 0

    def validate(self) -> bool:
        if not self.name.strip():
            raise ValueError("Название товара не может быть пустым")
        if self.price < 0:
            raise ValueError("Цена не может быть отрицательной")
        if self.in_stock < 0:
            raise ValueError("Количество на складе не может быть отрицательным")
        return True

    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'name': self.name,
            'price': self.price,
            'category': self.category,
            'in_stock': self.in_stock
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        return cls(
            id=data.get('id'),
            name=data['name'],
            price=float(data['price']),
            category=data.get('category', ''),
            in_stock=int(data.get('in_stock', 0))
        )


@dataclass
class OrderItem:
    product_id: int
    quantity: int
    price: float

    def validate(self) -> bool:
        if self.quantity <= 0:
            raise ValueError("Количество должно быть положительным")
        if self.price <= 0:
            raise ValueError("Цена должна быть положительной")
        return True

    def to_dict(self) -> Dict[str, Any]:
        return {
            'product_id': self.product_id,
            'quantity': self.quantity,
            'price': self.price
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        return cls(
            product_id=data['product_id'],
            quantity=data['quantity'],
            price=float(data['price'])
        )


@dataclass
class Order(Entity):
    id: Optional[int] = None
    client_id: int = 0
    order_date: datetime = field(default_factory=datetime.now)
    status: OrderStatus = OrderStatus.NEW
    total_amount: float = 0.0
    items: List[OrderItem] = field(default_factory=list)

    def validate(self) -> bool:
        if self.client_id <= 0:
            raise ValueError("Неверный ID клиента")
        if self.total_amount < 0:
            raise ValueError("Сумма заказа не может быть отрицательной")
        for item in self.items:
            item.validate()
        return True

    def add_item(self, item: OrderItem):
        item.validate()
        self.items.append(item)
        self.total_amount += item.price * item.quantity

    def calculate_total(self):
        """Пересчет общей суммы заказа"""
        self.total_amount = sum(item.price * item.quantity for item in self.items)
        return self.total_amount

    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'client_id': self.client_id,
            'order_date': self.order_date.isoformat(),
            'status': self.status.value,
            'total_amount': self.total_amount,
            'items': [item.to_dict() for item in self.items]
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        return cls(
            id=data.get('id'),
            client_id=data['client_id'],
            order_date=datetime.fromisoformat(data['order_date']),
            status=OrderStatus(data['status']),
            total_amount=float(data['total_amount']),
            items=[OrderItem.from_dict(item) for item in data['items']]
        )
