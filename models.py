# models.py
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional, Dict, Any
import re
from enum import Enum


class Entity(ABC):
    """
     Абстрактный базовый класс для всех сущностей системы.
     Определяет общий интерфейс для всех сущностей, включая методы валидации,
     сериализации и десериализации.
     Methods
     -------
     validate()
         Проверяет валидность данных сущности.
     to_dict()
         Преобразует сущность в словарь.
     from_dict(data)
         Создает сущность из словаря данных.
     """

    @abstractmethod
    def validate(self) -> bool:
        """
            Проверяет валидность данных сущности.
            Returns
            -------
            bool
                True если данные валидны, иначе False.
            Raises
            ------
            ValueError
                Если данные не проходят валидацию.
            """
        pass

    @abstractmethod
    def to_dict(self) -> Dict[str, Any]:
        """
         Преобразует сущность в словарь для сериализации.
         Returns
         -------
         Dict[str, Any]
             Словарь с данными сущности.
         """
        pass

    @classmethod
    @abstractmethod
    def from_dict(cls, data: Dict[str, Any]):
        """
        Создает экземпляр сущности из словаря данных.

        Parameters
        ----------
        data : Dict[str, Any]
            Словарь с данными для создания сущности.

        Returns
        -------
        Entity
            Экземпляр сущности.
        """
        pass


class OrderStatus(Enum):
    """
        Перечисление статусов заказа.

        Attributes
        ----------
        NEW : str
            Новый заказ.
        PROCESSING : str
            Заказ в обработке.
        COMPLETED : str
            Заказ выполнен.
        CANCELLED : str
            Заказ отменен.
        """
    NEW = "новый"
    PROCESSING = "в обработке"
    COMPLETED = "выполнен"
    CANCELLED = "отменен"


@dataclass
class Client(Entity):
    """
        Класс, представляющий клиента.

        Attributes
        ----------
        id : Optional[int], optional
            Уникальный идентификатор клиента. По умолчанию None.
        name : str, optional
            Имя клиента. По умолчанию пустая строка.
        email : str, optional
            Email клиента. По умолчанию пустая строка.
        phone : str, optional
            Телефон клиента. По умолчанию пустая строка.
        address : str, optional
            Адрес клиента. По умолчанию пустая строка.
        registration_date : datetime, optional
            Дата регистрации клиента. По умолчанию текущая дата и время.
        """
    id: Optional[int] = None
    name: str = ""
    email: str = ""
    phone: str = ""
    address: str = ""
    registration_date: datetime = field(default_factory=datetime.now)

    def get_formatted_date(self) -> str:
        """
                Безопасное форматирование даты регистрации в строку.

                Returns
                -------
                str
                    Дата в формате DD.MM.YYYY или "Неизвестная дата" при ошибке.
                """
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
        """
                Проверяет валидность данных клиента с помощью регулярных выражений.

                Returns
                -------
                bool
                    True если данные валидны.

                Raises
                ------
                ValueError
                    Если имя пустое, email или телефон имеют неверный формат.
                """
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
        """
            Преобразует клиента в словарь для сериализации.

            Returns
            -------
            Dict[str, Any]
                Словарь с данными клиента.
            """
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
        """
            Создает клиента из словаря данных.

            Parameters
            ----------
            data : Dict[str, Any]
                Словарь с данными клиента.

            Returns
            -------
            Client
                Экземпляр класса Client.
            """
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
    """
     Класс, представляющий товар.

     Attributes
     ----------
     id : Optional[int], optional
         Уникальный идентификатор товара. По умолчанию None.
     name : str, optional
         Название товара. По умолчанию пустая строка.
     price : float, optional
         Цена товара. По умолчанию 0.0.
     category : str, optional
         Категория товара. По умолчанию пустая строка.
     in_stock : int, optional
         Количество товара на складе. По умолчанию 0.
     """
    id: Optional[int] = None
    name: str = ""
    price: float = 0.0
    category: str = ""
    in_stock: int = 0

    def validate(self) -> bool:
        """
                Проверяет валидность данных товара.

                Returns
                -------
                bool
                    True если данные валидны.

                Raises
                ------
                ValueError
                    Если название пустое, цена или количество отрицательные.
                """
        if not self.name.strip():
            raise ValueError("Название товара не может быть пустым")
        if self.price < 0:
            raise ValueError("Цена не может быть отрицательной")
        if self.in_stock < 0:
            raise ValueError("Количество на складе не может быть отрицательным")
        return True

    def to_dict(self) -> Dict[str, Any]:
        """
                Преобразует товар в словарь для сериализации.

                Returns
                -------
                Dict[str, Any]
                    Словарь с данными товара.
                """
        return {
            'id': self.id,
            'name': self.name,
            'price': self.price,
            'category': self.category,
            'in_stock': self.in_stock
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        """
                Создает товар из словаря данных.

                Parameters
                ----------
                data : Dict[str, Any]
                    Словарь с данными товара.

                Returns
                -------
                Product
                    Экземпляр класса Product.
                """
        return cls(
            id=data.get('id'),
            name=data['name'],
            price=float(data['price']),
            category=data.get('category', ''),
            in_stock=int(data.get('in_stock', 0))
        )


@dataclass
class OrderItem:
    """
        Класс, представляющий позицию в заказе.

        Attributes
        ----------
        product_id : int
            Идентификатор товара.
        quantity : int
            Количество товара в позиции.
        price : float
            Цена товара на момент заказа.
        """
    product_id: int
    quantity: int
    price: float

    def validate(self) -> bool:
        """
                Проверяет валидность данных позиции заказа.

                Returns
                -------
                bool
                    True если данные валидны.

                Raises
                ------
                ValueError
                    Если количество или цена не положительные.
                """
        if self.quantity <= 0:
            raise ValueError("Количество должно быть положительным")
        if self.price <= 0:
            raise ValueError("Цена должна быть положительной")
        return True

    def to_dict(self) -> Dict[str, Any]:
        """
                Преобразует позицию заказа в словарь для сериализации.

                Returns
                -------
                Dict[str, Any]
                    Словарь с данными позиции заказа.
                """
        return {
            'product_id': self.product_id,
            'quantity': self.quantity,
            'price': self.price
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        """
                Создает позицию заказа из словаря данных.

                Parameters
                ----------
                data : Dict[str, Any]
                    Словарь с данными позиции заказа.

                Returns
                -------
                OrderItem
                    Экземпляр класса OrderItem.
                """
        return cls(
            product_id=data['product_id'],
            quantity=data['quantity'],
            price=float(data['price'])
        )


@dataclass
class Order(Entity):
    """
        Класс, представляющий заказ.

        Attributes
        ----------
        id : Optional[int], optional
            Уникальный идентификатор заказа. По умолчанию None.
        client_id : int, optional
            Идентификатор клиента. По умолчанию 0.
        order_date : datetime, optional
            Дата создания заказа. По умолчанию текущая дата и время.
        status : OrderStatus, optional
            Статус заказа. По умолчанию OrderStatus.NEW.
        total_amount : float, optional
            Общая сумма заказа. По умолчанию 0.0.
        items : List[OrderItem], optional
            Список позиций заказа. По умолчанию пустой список.
        """
    id: Optional[int] = None
    client_id: int = 0
    order_date: datetime = field(default_factory=datetime.now)
    status: OrderStatus = OrderStatus.NEW
    total_amount: float = 0.0
    items: List[OrderItem] = field(default_factory=list)

    def validate(self) -> bool:
        """
            Проверяет валидность данных заказа.

            Returns
            -------
            bool
                True если данные валидны.

            Raises
            ------
            ValueError
                Если ID клиента неверный, сумма отрицательная или позиции невалидны.
            """
        if self.client_id <= 0:
            raise ValueError("Неверный ID клиента")
        if self.total_amount < 0:
            raise ValueError("Сумма заказа не может быть отрицательной")
        for item in self.items:
            item.validate()
        return True

    def add_item(self, item: OrderItem):
        """
                Добавляет позицию в заказ и пересчитывает общую сумму.

                Parameters
                ----------
                item : OrderItem
                    Позиция заказа для добавления.

                Raises
                ------
                ValueError
                    Если позиция не проходит валидацию.
                """
        item.validate()
        self.items.append(item)
        self.total_amount += item.price * item.quantity

    def calculate_total(self):
        """
                Пересчитывает общую сумму заказа на основе позиций.

                Returns
                -------
                float
                    Новая общая сумма заказа.
                """
        """Пересчет общей суммы заказа"""
        self.total_amount = sum(item.price * item.quantity for item in self.items)
        return self.total_amount

    def to_dict(self) -> Dict[str, Any]:
        """
                Преобразует заказ в словарь для сериализации.

                Returns
                -------
                Dict[str, Any]
                    Словарь с данными заказа.
                """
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
        """
                Создает заказ из словаря данных.

                Parameters
                ----------
                data : Dict[str, Any]
                    Словарь с данными заказа.

                Returns
                -------
                Order
                    Экземпляр класса Order.
                """
        return cls(
            id=data.get('id'),
            client_id=data['client_id'],
            order_date=datetime.fromisoformat(data['order_date']),
            status=OrderStatus(data['status']),
            total_amount=float(data['total_amount']),
            items=[OrderItem.from_dict(item) for item in data['items']]
        )
