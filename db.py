# db.py
import sqlite3
import json
from pathlib import Path
from typing import List, Optional, Dict, Any, Type, TypeVar, Generic
from abc import ABC, abstractmethod
from datetime import datetime
from models import Client, Product, Order, OrderItem, Entity, OrderStatus

T = TypeVar('T', bound=Entity)


class Repository(ABC, Generic[T]):
    """Абстрактный репозиторий для работы с сущностями"""

    @abstractmethod
    def add(self, entity: T) -> int:
        pass

    @abstractmethod
    def get(self, id: int) -> Optional[T]:
        pass

    @abstractmethod
    def get_all(self) -> List[T]:
        pass

    @abstractmethod
    def update(self, entity: T) -> bool:
        pass

    @abstractmethod
    def delete(self, id: int) -> bool:
        pass


class SQLiteRepository(Repository[T]):
    """Базовая реализация репозитория для SQLite"""

    def __init__(self, db_path: str, entity_class: Type[T]):
        self.db_path = db_path
        self.entity_class = entity_class
        self.table_name = entity_class.__name__.lower() + 's'

    def get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _parse_datetime(self, date_str):
        """Парсинг строки даты в объект datetime"""
        if isinstance(date_str, datetime):
            return date_str
        try:
            return datetime.fromisoformat(date_str)
        except (ValueError, TypeError):
            return datetime.now()


class ClientRepository(SQLiteRepository[Client]):
    def __init__(self, db_path: str):
        super().__init__(db_path, Client)

    def add(self, client: Client) -> int:
        client.validate()
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO clients (name, email, phone, address, registration_date)
                VALUES (?, ?, ?, ?, ?)
            ''', (client.name, client.email, client.phone,
                  client.address, client.registration_date))
            conn.commit()
            return cursor.lastrowid

    def get(self, id: int) -> Optional[Client]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM clients WHERE id = ?", (id,))
            row = cursor.fetchone()
            if not row:
                return None

            row_dict = dict(row)
            # Преобразуем строку даты в datetime
            row_dict['registration_date'] = self._parse_datetime(row_dict['registration_date'])
            return Client(**row_dict)

    def get_all(self) -> List[Client]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM clients ORDER BY name")
            clients = []
            for row in cursor.fetchall():
                row_dict = dict(row)
                # Преобразуем строку даты в datetime
                row_dict['registration_date'] = self._parse_datetime(row_dict['registration_date'])
                clients.append(Client(**row_dict))
            return clients

    def update(self, client: Client) -> bool:
        client.validate()
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE clients 
                SET name = ?, email = ?, phone = ?, address = ?, registration_date = ?
                WHERE id = ?
            ''', (client.name, client.email, client.phone,
                  client.address, client.registration_date, client.id))
            conn.commit()
            return cursor.rowcount > 0

    def delete(self, id: int) -> bool:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM clients WHERE id = ?", (id,))
            conn.commit()
            return cursor.rowcount > 0

    def search(self, search_term: str) -> List[Client]:
        """Поиск клиентов по всем полям"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            search_pattern = f'%{search_term}%'
            cursor.execute('''
                SELECT * FROM clients 
                WHERE name LIKE ? OR email LIKE ? OR phone LIKE ? OR address LIKE ?
                ORDER BY name
            ''', (search_pattern, search_pattern, search_pattern, search_pattern))

            clients = []
            for row in cursor.fetchall():
                row_dict = dict(row)
                row_dict['registration_date'] = self._parse_datetime(row_dict['registration_date'])
                clients.append(Client(**row_dict))
            return clients


class ProductRepository(SQLiteRepository[Product]):
    def __init__(self, db_path: str):
        super().__init__(db_path, Product)

    def add(self, product: Product) -> int:
        product.validate()
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO products (name, price, category, in_stock)
                VALUES (?, ?, ?, ?)
            ''', (product.name, product.price, product.category, product.in_stock))
            conn.commit()
            return cursor.lastrowid

    def get(self, id: int) -> Optional[Product]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM products WHERE id = ?", (id,))
            row = cursor.fetchone()
            return Product(**dict(row)) if row else None

    def get_all(self) -> List[Product]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM products ORDER BY name")
            return [Product(**dict(row)) for row in cursor.fetchall()]

    def get_by_category(self, category: str) -> List[Product]:
        """Получение товаров по категории"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM products WHERE category = ? ORDER BY name", (category,))
            return [Product(**dict(row)) for row in cursor.fetchall()]

    def get_categories(self) -> List[str]:
        """Получение всех категорий"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT DISTINCT category FROM products WHERE category IS NOT NULL AND category != '' ORDER BY category")
            return [row[0] for row in cursor.fetchall()]

    def search(self, search_term: str) -> List[Product]:
        """Поиск товаров по названию и категории"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            search_pattern = f'%{search_term}%'
            cursor.execute('''
                SELECT * FROM products 
                WHERE name LIKE ? OR category LIKE ?
                ORDER BY name
            ''', (search_pattern, search_pattern))
            return [Product(**dict(row)) for row in cursor.fetchall()]

    def update(self, product: Product) -> bool:
        product.validate()
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE products 
                SET name = ?, price = ?, category = ?, in_stock = ?
                WHERE id = ?
            ''', (product.name, product.price, product.category, product.in_stock, product.id))
            conn.commit()
            return cursor.rowcount > 0

    def update_stock(self, product_id: int, quantity: int) -> bool:
        """Обновление количества товара на складе"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE products 
                SET in_stock = ?
                WHERE id = ?
            ''', (quantity, product_id))
            conn.commit()
            return cursor.rowcount > 0

    def delete(self, id: int) -> bool:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM products WHERE id = ?", (id,))
            conn.commit()
            return cursor.rowcount > 0


class OrderRepository(SQLiteRepository[Order]):
    def __init__(self, db_path: str):
        super().__init__(db_path, Order)

    def get_all_with_client_info(self) -> List[Dict]:
        """Получение всех заказов с информацией о клиентах"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute('''
                SELECT o.*, c.name as client_name, c.email as client_email,
                       COUNT(oi.id) as items_count
                FROM orders o 
                JOIN clients c ON o.client_id = c.id 
                LEFT JOIN order_items oi ON o.id = oi.order_id
                GROUP BY o.id
                ORDER BY o.order_date DESC
            ''')

            orders = []
            for row in cursor.fetchall():
                order_data = dict(row)
                order_data['order_date'] = self._parse_datetime(order_data['order_date'])
                orders.append(order_data)

            return orders

    def get_orders_by_status(self, status: OrderStatus) -> List[Dict]:
        """Получение заказов по статусу"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute('''
                SELECT o.*, c.name as client_name, 
                       COUNT(oi.id) as items_count
                FROM orders o 
                JOIN clients c ON o.client_id = c.id 
                LEFT JOIN order_items oi ON o.id = oi.order_id
                WHERE o.status = ?
                GROUP BY o.id
                ORDER BY o.order_date DESC
            ''', (status.value,))

            orders = []
            for row in cursor.fetchall():
                order_data = dict(row)
                order_data['order_date'] = self._parse_datetime(order_data['order_date'])
                orders.append(order_data)

            return orders

    def get_orders_by_date_range(self, date_from: str, date_to: str) -> List[Dict]:
        """Получение заказов за период"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute('''
                SELECT o.*, c.name as client_name, 
                       COUNT(oi.id) as items_count
                FROM orders o 
                JOIN clients c ON o.client_id = c.id 
                LEFT JOIN order_items oi ON o.id = oi.order_id
                WHERE o.order_date BETWEEN ? AND ?
                GROUP BY o.id
                ORDER BY o.order_date DESC
            ''', (date_from, date_to))

            orders = []
            for row in cursor.fetchall():
                order_data = dict(row)
                order_data['order_date'] = self._parse_datetime(order_data['order_date'])
                orders.append(order_data)

            return orders

    def add(self, order: Order) -> int:
        order.validate()
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Добавляем заказ
            cursor.execute('''
                INSERT INTO orders (client_id, order_date, status, total_amount)
                VALUES (?, ?, ?, ?)
            ''', (order.client_id, order.order_date, order.status.value, order.total_amount))
            order_id = cursor.lastrowid

            # Добавляем элементы заказа
            for item in order.items:
                cursor.execute('''
                    INSERT INTO order_items (order_id, product_id, quantity, price)
                    VALUES (?, ?, ?, ?)
                ''', (order_id, item.product_id, item.quantity, item.price))

            conn.commit()
            return order_id

    def get(self, id: int) -> Optional[Order]:
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Получаем основную информацию о заказе
            cursor.execute("SELECT * FROM orders WHERE id = ?", (id,))
            order_row = cursor.fetchone()
            if not order_row:
                return None

            # Получаем элементы заказа
            cursor.execute('''
                SELECT oi.*, p.name as product_name 
                FROM order_items oi 
                JOIN products p ON oi.product_id = p.id 
                WHERE oi.order_id = ?
            ''', (id,))
            items_data = cursor.fetchall()

            # Создаем объект Order
            order_data = dict(order_row)
            order_data['order_date'] = self._parse_datetime(order_data['order_date'])

            order = Order(
                id=order_data['id'],
                client_id=order_data['client_id'],
                order_date=order_data['order_date'],
                status=OrderStatus(order_data['status']),
                total_amount=order_data['total_amount']
            )

            # Добавляем элементы заказа
            for item in items_data:
                order_item = OrderItem(
                    product_id=item['product_id'],
                    quantity=item['quantity'],
                    price=item['price']
                )
                order.items.append(order_item)

            return order

    def get_all(self) -> List[Order]:
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Получаем все заказы
            cursor.execute('''
                SELECT o.*, c.name as client_name 
                FROM orders o 
                JOIN clients c ON o.client_id = c.id 
                ORDER BY o.order_date DESC
            ''')
            orders_data = cursor.fetchall()

            orders = []
            for order_data in orders_data:
                row_dict = dict(order_data)
                row_dict['order_date'] = self._parse_datetime(row_dict['order_date'])

                order = Order(
                    id=row_dict['id'],
                    client_id=row_dict['client_id'],
                    order_date=row_dict['order_date'],
                    status=OrderStatus(row_dict['status']),
                    total_amount=row_dict['total_amount']
                )
                orders.append(order)

            return orders

    def update(self, order: Order) -> bool:
        order.validate()
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Обновляем заказ
            cursor.execute('''
                UPDATE orders 
                SET client_id = ?, order_date = ?, status = ?, total_amount = ?
                WHERE id = ?
            ''', (order.client_id, order.order_date, order.status.value, order.total_amount, order.id))

            # Удаляем старые элементы заказа
            cursor.execute("DELETE FROM order_items WHERE order_id = ?", (order.id,))

            # Добавляем новые элементы заказа
            for item in order.items:
                cursor.execute('''
                    INSERT INTO order_items (order_id, product_id, quantity, price)
                    VALUES (?, ?, ?, ?)
                ''', (order.id, item.product_id, item.quantity, item.price))

            conn.commit()
            return cursor.rowcount > 0

    def delete(self, id: int) -> bool:
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Удаляем элементы заказа
            cursor.execute("DELETE FROM order_items WHERE order_id = ?", (id,))

            # Удаляем заказ
            cursor.execute("DELETE FROM orders WHERE id = ?", (id,))

            conn.commit()
            return cursor.rowcount > 0


class Database:
    """Фасад для работы со всеми репозиториями"""

    def __init__(self, db_path: str = "data/database.db"):
        self.db_path = db_path
        Path("data").mkdir(exist_ok=True)

        self.clients = ClientRepository(db_path)
        self.products = ProductRepository(db_path)
        self.orders = OrderRepository(db_path)

        self.init_database()

    def init_database(self):
        """Инициализация структуры БД"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            # Таблица клиентов
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS clients (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT UNIQUE,
                    phone TEXT,
                    address TEXT,
                    registration_date DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            # Таблица товаров
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    price REAL NOT NULL,
                    category TEXT,
                    in_stock INTEGER DEFAULT 0
                )
            ''')

            # Таблица заказов
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS orders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    client_id INTEGER,
                    order_date DATETIME DEFAULT CURRENT_TIMESTAMP,
                    status TEXT DEFAULT 'новый',
                    total_amount REAL DEFAULT 0,
                    FOREIGN KEY (client_id) REFERENCES clients (id)
                )
            ''')

            # Таблица элементов заказа
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS order_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    order_id INTEGER,
                    product_id INTEGER,
                    quantity INTEGER DEFAULT 1,
                    price REAL NOT NULL,
                    FOREIGN KEY (order_id) REFERENCES orders (id),
                    FOREIGN KEY (product_id) REFERENCES products (id)
                )
            ''')

            # Добавляем тестовые данные, если таблицы пустые
            cursor.execute("SELECT COUNT(*) FROM clients")
            if cursor.fetchone()[0] == 0:
                self.add_test_data(cursor)

            conn.commit()

    def add_test_data(self, cursor):
        """Добавление тестовых данных"""
        # Тестовые клиенты
        test_clients = [
            ('Иван Иванов', 'ivan@mail.ru', '+7 (912) 345-67-89', 'Москва, ул. Ленина, 1'),
            ('Петр Петров', 'petr@mail.ru', '8-912-345-67-90', 'Санкт-Петербург, Невский пр., 10'),
            ('Мария Сидорова', 'maria@yandex.ru', '+79123456791', 'Екатеринбург, ул. Мира, 5')
        ]

        for name, email, phone, address in test_clients:
            cursor.execute('''
                INSERT INTO clients (name, email, phone, address)
                VALUES (?, ?, ?, ?)
            ''', (name, email, phone, address))

        # Тестовые товары
        test_products = [
            ('Ноутбук HP', 50000.0, 'Электроника', 10),
            ('Мышь беспроводная', 1500.0, 'Аксессуары', 25),
            ('Клавиатура механическая', 3500.0, 'Аксессуары', 15),
            ('Монитор 24"', 20000.0, 'Электроника', 8)
        ]

        for name, price, category, in_stock in test_products:
            cursor.execute('''
                INSERT INTO products (name, price, category, in_stock)
                VALUES (?, ?, ?, ?)
            ''', (name, price, category, in_stock))

    def export_to_json(self, entity_type: str, filename: str):
        """Экспорт данных в JSON файл"""
        entities = []
        if entity_type == 'clients':
            entities = self.clients.get_all()
        elif entity_type == 'products':
            entities = self.products.get_all()
        elif entity_type == 'orders':
            entities = self.orders.get_all()

        data = [entity.to_dict() for entity in entities]
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def import_from_json(self, entity_type: str, filename: str):
        """Импорт данных из JSON файла"""
        with open(filename, 'r', encoding='utf-8') as f:
            data = json.load(f)

        for item in data:
            try:
                if entity_type == 'clients':
                    client = Client.from_dict(item)
                    self.clients.add(client)
                elif entity_type == 'products':
                    product = Product.from_dict(item)
                    self.products.add(product)
                elif entity_type == 'orders':
                    order = Order.from_dict(item)
                    self.orders.add(order)
            except Exception as e:
                print(f"Ошибка импорта: {e}")

    def export_to_csv(self, entity_type: str, filename: str):
        """Экспорт данных в CSV файл"""
        import csv

        entities = []
        if entity_type == 'clients':
            entities = self.clients.get_all()
        elif entity_type == 'products':
            entities = self.products.get_all()

        if entities:
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                # Заголовки
                writer.writerow(entities[0].to_dict().keys())
                # Данные
                for entity in entities:
                    writer.writerow(entity.to_dict().values())

    def get_orders_with_details(self, filters: Optional[Dict] = None) -> List[Dict]:
        """Получение заказов с детальной информацией и фильтрами"""
        if not filters:
            return self.orders.get_all_with_client_info()

        status = filters.get('status')
        date_from = filters.get('date_from')
        date_to = filters.get('date_to')

        if status:
            return self.orders.get_orders_by_status(OrderStatus(status))
        elif date_from and date_to:
            return self.orders.get_orders_by_date_range(date_from, date_to)
        else:
            return self.orders.get_all_with_client_info()