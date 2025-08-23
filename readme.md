🛍️ Система управления заказами
Простая система для управления клиентами, товарами и заказами с валидацией данных и сериализацией.

📦 Структура проекта
text
project/
├──main.py              # Точка входа
├──models.py            # Основные классы данных
├──db.py                # Работа с базой данных 
├──analysis.py          # Анализ и визуализация данных
├──gui.py               # Графический интерфейс (Tkinter)
├──utils.py             # Вспомогательные функции (экспорт/импорт) 
├──README.md            # Документация 
└──tests                # Каталог с тестами с использованием unitest   
   ├──run_tests.py      # Запуск всех тестов
   ├──test_analysis.py  # Тесты функционала анализа и визуализации данных
   └──tests_models.py   # Тесты функционала работы с данными


🏗️ Архитектура
Базовый класс Entity
Абстрактный базовый класс, определяющий общий интерфейс для всех сущностей:

class Entity(ABC):
    @abstractmethod
    def validate(self) -> bool: ...
    @abstractmethod
    def to_dict(self) -> Dict[str, Any]: ...
    @classmethod
    @abstractmethod
    def from_dict(cls, data: Dict[str, Any]): ...

Модели данных
🔹 Client - Клиент
Поля: id, name, email, phone, address, registration_date
Валидация: проверка email и телефона с помощью regex

🔹 Product - Товар
Поля: id, name, price, category, in_stock
Валидация: проверка цены и количества на складе

🔹 OrderItem - Позиция заказа
Поля: product_id, quantity, price
Валидация: положительные значения количества и цены

🔹 Order - Заказ
Поля: id, client_id, order_date, status, total_amount, items
Методы: add_item(), calculate_total()
Валидация: проверка клиента, суммы и позиций заказа

🔹 OrderStatus - Статусы заказа
NEW - новый
PROCESSING - в обработке
COMPLETED - выполнен
CANCELLED - отменен

📋 Функциональность
✅ Валидация данных
Email и телефон клиента проверяются regex-шаблонами
Цены и количества должны быть положительными
Автоматическая проверка при добавлении элементов

💾 Сериализация
Методы to_dict() и from_dict() для всех сущностей
Поддержка преобразования datetime в строку и обратно
Легкая интеграция с JSON и базами данных

🎯 Бизнес-логика
Автоматический пересчет суммы заказа
Управление статусами заказов
Контроль остатков товаров

🧪 Тестирование
Запуск тестов: run_tests.py

🔄 Сериализация в JSON
python
import json
# Преобразование в словарь и JSON
client_dict = client.to_dict()
client_json = json.dumps(client_dict, ensure_ascii=False, indent=2)
# Восстановление из JSON
client_data = json.loads(client_json)
restored_client = Client.from_dict(client_data)

🛠️ Расширение системы
Добавление новой сущности
python
@dataclass
class NewEntity(Entity):
    field1: str
    field2: int

    def validate(self) -> bool:
        # ваша логика валидации
        pass

    def to_dict(self) -> Dict[str, Any]:
        # преобразование в словарь
        pass

    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        # создание из словаря
        pass

📝 Требования
Python 3.7+