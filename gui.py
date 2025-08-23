# gui.py
import tkinter as tk
import matplotlib.pyplot as plt
from tkinter import ttk, messagebox, scrolledtext
from typing import List, Optional, Callable, Dict, Any
from datetime import datetime
from pathlib import Path

from envs.malkov_env.Lib import os

from models import Client, Product, Order, OrderItem, OrderStatus
from db import Database
from utils import handle_errors
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from analysis import DataAnalyzer

class MainApp:
    """
        Главное приложение для управления интернет-магазином.

        Attributes
        ----------
        root : tk.Tk
            Корневое окно приложения
        db : Database
            Объект для работы с базой данных
        current_client : Client, optional
            Текущий выбранный клиент
        current_order : Order, optional
            Текущий выбранный заказ
        analyzer : DataAnalyzer
            Анализатор данных для построения графиков
        notebook : ttk.Notebook
            Виджет для управления вкладками
        analytics_notebook : ttk.Notebook, optional
            Виджет для вкладок аналитики
        dynamics_frame : ttk.Frame, optional
            Фрейм для графиков динамики
        clients_frame : ttk.Frame, optional
            Фрейм для анализа клиентов
        network_frame : ttk.Frame, optional
            Фрейм для графа связей
        period_var : tk.StringVar, optional
            Переменная для хранения периода анализа
        clients_tree : ttk.Treeview
            Таблица клиентов
        products_tree : ttk.Treeview
            Таблица товаров
        orders_tree : ttk.Treeview
            Таблица заказов
        client_search_var : tk.StringVar, optional
            Переменная для поиска клиентов
        date_from_var : tk.StringVar
            Переменная для даты начала периода
        date_to_var : tk.StringVar
            Переменная для даты окончания периода
        status_var : tk.StringVar
            Переменная для статуса заказа
        status_filter_var : tk.StringVar
            Переменная для фильтрации по статусу
        """
    def __init__(self, root: tk.Tk, db: Database):
        self.root = root
        self.db = db
        self.current_client = None
        self.current_order = None
        self.analyzer = DataAnalyzer(db)
        self.notebook = None
        self.analytics_notebook = None
        self.dynamics_frame = None
        self.clients_frame = None
        self.network_frame = None
        self.categories_frame = None
        self.period_var = None
        self.clients_tree = None
        self.products_tree = None
        self.orders_tree = None
        self.client_search_var = None
        self.date_from_var = None
        self.date_to_var = None
        self.status_var = None
        self.status_filter_var = None

        self.setup_gui()

    def setup_gui(self):
        """
                Настройка основного графического интерфейса приложения.

                Создает главное окно, настраивает стили, создает меню и вкладки,
                инициализирует статусную строку.
                """
        self.root.title("Менеджер интернет-магазина")
        self.root.geometry("1400x800")

        # Стилизация
        self.setup_styles()

        # Главное меню
        self.create_menu()

        # Создаем notebook
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)

        # Cоздаем вкладки
        self.create_clients_tab()
        self.create_products_tab()
        self.create_orders_tab()
        self.create_analytics_tab()

        # Статус бар
        self.status_var = tk.StringVar()
        self.status_bar = ttk.Label(self.root, textvariable=self.status_var,
                                    relief='sunken', anchor='w')
        self.status_bar.pack(side='bottom', fill='x')
        self.update_status("Готов к работе")

    def setup_styles(self):
        """Настройка стилей виджетов"""
        style = ttk.Style()

        # Базовые стили
        style.configure('TButton', padding=6, font=('Arial', 9))
        style.configure('Treeview', rowheight=25, font=('Arial', 9))
        style.configure('Treeview.Heading', font=('Arial', 10, 'bold'))
        style.configure('Title.TLabel', font=('Arial', 12, 'bold'))

        # Стиль для основных кнопок
        style.configure('Primary.TButton', padding=8, font=('Arial', 10, 'bold'))

        # Стиль для кнопок в диалогах
        style.configure('Dialog.TButton', padding=6, width=12)

    def create_menu(self):
        """Создание главного меню"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Файл", menu=file_menu)
        file_menu.add_command(label="Экспорт данных", command=self.export_data)
        file_menu.add_command(label="Импорт данных", command=self.import_data)
        file_menu.add_separator()
        file_menu.add_command(label="Выход", command=self.root.quit)

        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Сервис", menu=tools_menu)
        tools_menu.add_command(label="Резервная копия", command=self.backup_database)
        tools_menu.add_command(label="Восстановление", command=self.restore_database)

        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Справка", menu=help_menu)
        help_menu.add_command(label="О программе", command=self.show_about)

    def create_clients_tab(self):
        """Вкладка для работы с клиентами"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Клиенты")

        # Панель инструментов
        toolbar = ttk.Frame(frame)
        toolbar.pack(fill='x', padx=10, pady=10)

        ttk.Button(toolbar, text="Добавить клиента",
                   command=self.add_client_dialog).pack(side='left', padx=5)
        ttk.Button(toolbar, text="Редактировать",
                   command=self.edit_client_dialog).pack(side='left', padx=5)
        ttk.Button(toolbar, text="Удалить",
                   command=self.delete_client).pack(side='left', padx=5)
        ttk.Button(toolbar, text="Обновить",
                   command=self.load_clients).pack(side='left', padx=5)

        # Таблица клиентов
        table_frame = ttk.Frame(frame)
        table_frame.pack(fill='both', expand=True, padx=10, pady=5)

        columns = ('id', 'name', 'email', 'phone', 'address', 'registration_date')
        self.clients_tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=20)

        column_config = {
            'id': {'text': 'ID', 'width': 50},
            'name': {'text': 'ФИО', 'width': 200},
            'email': {'text': 'Email', 'width': 200},
            'phone': {'text': 'Телефон', 'width': 120},
            'address': {'text': 'Адрес', 'width': 250},
            'registration_date': {'text': 'Дата регистрации', 'width': 120}
        }

        for col, config in column_config.items():
            self.clients_tree.heading(col, text=config['text'])
            self.clients_tree.column(col, width=config['width'])

        # Полосы прокрутки
        v_scrollbar = ttk.Scrollbar(table_frame, orient='vertical',
                                    command=self.clients_tree.yview)
        h_scrollbar = ttk.Scrollbar(table_frame, orient='horizontal',
                                    command=self.clients_tree.xview)
        self.clients_tree.configure(yscrollcommand=v_scrollbar.set,
                                    xscrollcommand=h_scrollbar.set)

        self.clients_tree.grid(row=0, column=0, sticky='nsew')
        v_scrollbar.grid(row=0, column=1, sticky='ns')
        h_scrollbar.grid(row=1, column=0, sticky='ew')

        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        # Привязка событий
        self.clients_tree.bind('<Double-1>', self.on_client_double_click)
        self.clients_tree.bind('<<TreeviewSelect>>', self.on_client_select)

        # Загрузка данных
        self.load_clients()

    @handle_errors
    def load_clients(self):
        """Загрузка клиентов в таблицу"""
        for item in self.clients_tree.get_children():
            self.clients_tree.delete(item)

        clients = self.db.clients.get_all()
        for client in clients:
            # Используем безопасный метод форматирования даты
            date_str = client.get_formatted_date() if hasattr(client, 'get_formatted_date') else "Неизвестная дата"

            self.clients_tree.insert('', 'end', values=(
                client.id,
                client.name,
                client.email,
                client.phone,
                client.address,
                date_str
            ))

        self.update_status(f"Загружено {len(clients)} клиентов")

    def on_client_double_click(self, event):
        """Обработка двойного клика по клиенту"""
        self.edit_client_dialog()

    def on_client_select(self, event):
        """Обработка выбора клиента"""
        selection = self.clients_tree.selection()
        if selection:
            item = selection[0]
            client_id = self.clients_tree.item(item)['values'][0]
            self.current_client = self.db.clients.get(client_id)

    @handle_errors
    def add_client_dialog(self):
        """Диалог добавления клиента"""
        dialog = ClientDialog(self.root, self.db)
        self.root.wait_window(dialog.top)
        if dialog.result:
            self.load_clients()
            self.update_status("Клиент добавлен успешно")

    @handle_errors
    def edit_client_dialog(self):
        """Диалог редактирования клиента"""
        if not self.current_client:
            messagebox.showwarning("Внимание", "Выберите клиента для редактирования")
            return

        dialog = ClientDialog(self.root, self.db, self.current_client)
        self.root.wait_window(dialog.top)
        if dialog.result:
            self.load_clients()
            self.update_status("Данные клиента обновлены")

    @handle_errors
    def delete_client(self):
        """Удаление выбранного клиента"""
        if not self.current_client:
            messagebox.showwarning("Внимание", "Выберите клиента для удаления")
            return

        if messagebox.askyesno("Подтверждение",
                               f"Удалить клиента {self.current_client.name}?"):
            try:
                self.db.clients.delete(self.current_client.id)
                self.load_clients()
                self.current_client = None
                self.update_status("Клиент удален")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось удалить клиента: {e}")

    def create_orders_tab(self):
        """Вкладка для работы с заказами"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Заказы")
        self.setup_orders_interface(frame)

    def setup_orders_interface(self, parent):
        """Настройка интерфейса заказов"""
        filter_frame = ttk.LabelFrame(parent, text="Фильтры заказов", padding=10)
        filter_frame.pack(fill='x', padx=10, pady=5)

        ttk.Label(filter_frame, text="Период:").grid(row=0, column=0, padx=5, sticky='e')
        self.date_from_var = tk.StringVar()
        self.date_to_var = tk.StringVar()
        ttk.Entry(filter_frame, textvariable=self.date_from_var, width=12).grid(row=0, column=1, padx=2)
        ttk.Label(filter_frame, text="по").grid(row=0, column=2)
        ttk.Entry(filter_frame, textvariable=self.date_to_var, width=12).grid(row=0, column=3, padx=2)

        ttk.Label(filter_frame, text="Статус:").grid(row=0, column=4, padx=5, sticky='e')
        self.status_var = tk.StringVar()
        status_combo = ttk.Combobox(filter_frame, textvariable=self.status_var,
                                    values=[s.value for s in OrderStatus], width=15)
        status_combo.grid(row=0, column=5, padx=5)

        ttk.Button(filter_frame, text="Применить",
                   command=self.apply_order_filters).grid(row=0, column=6, padx=5)
        ttk.Button(filter_frame, text="Сброс",
                   command=self.reset_order_filters).grid(row=0, column=7, padx=5)

        toolbar = ttk.Frame(parent)
        toolbar.pack(fill='x', padx=10, pady=5)

        ttk.Button(toolbar, text="Новый заказ",
                   command=self.create_order_dialog).pack(side='left', padx=5)
        ttk.Button(toolbar, text="Просмотреть",
                   command=self.view_order_details).pack(side='left', padx=5)
        ttk.Button(toolbar, text="Изменить статус",
                   command=self.change_order_status).pack(side='left', padx=5)
        ttk.Button(toolbar, text="Удалить",
                   command=self.delete_order).pack(side='left', padx=5)

        self.setup_orders_table(parent)

    def setup_orders_table(self, parent):
        """Настройка таблицы заказов"""
        table_frame = ttk.Frame(parent)
        table_frame.pack(fill='both', expand=True, padx=10, pady=5)

        columns = ('id', 'client_name', 'order_date', 'status', 'total_amount', 'items_count')
        self.orders_tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=15)

        column_config = {
            'id': {'text': 'ID', 'width': 60},
            'client_name': {'text': 'Клиент', 'width': 200},
            'order_date': {'text': 'Дата заказа', 'width': 120},
            'status': {'text': 'Статус', 'width': 120},
            'total_amount': {'text': 'Сумма', 'width': 100},
            'items_count': {'text': 'Товаров', 'width': 80}
        }

        for col, config in column_config.items():
            self.orders_tree.heading(col, text=config['text'])
            self.orders_tree.column(col, width=config['width'])

        v_scrollbar = ttk.Scrollbar(table_frame, orient='vertical',
                                    command=self.orders_tree.yview)
        h_scrollbar = ttk.Scrollbar(table_frame, orient='horizontal',
                                    command=self.orders_tree.xview)
        self.orders_tree.configure(yscrollcommand=v_scrollbar.set,
                                   xscrollcommand=h_scrollbar.set)

        self.orders_tree.grid(row=0, column=0, sticky='nsew')
        v_scrollbar.grid(row=0, column=1, sticky='ns')
        h_scrollbar.grid(row=1, column=0, sticky='ew')

        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        self.orders_tree.bind('<<TreeviewSelect>>', self.on_order_select)
        self.load_orders()

    def create_products_tab(self):
        """Вкладка для работы с товарами"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Товары")

        # Панель инструментов
        toolbar = ttk.Frame(frame)
        toolbar.pack(fill='x', padx=10, pady=10)

        ttk.Button(toolbar, text="Добавить товар",
                   command=self.add_product_dialog).pack(side='left', padx=5)
        ttk.Button(toolbar, text="Редактировать",
                   command=self.edit_product_dialog).pack(side='left', padx=5)
        ttk.Button(toolbar, text="Удалить",
                   command=self.delete_product).pack(side='left', padx=5)
        ttk.Button(toolbar, text="Обновить",
                   command=self.load_products).pack(side='left', padx=5)

        # Таблица товаров
        table_frame = ttk.Frame(frame)
        table_frame.pack(fill='both', expand=True, padx=10, pady=5)

        columns = ('id', 'name', 'price', 'category', 'in_stock')
        self.products_tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=20)

        # Настройка колонок
        column_config = {
            'id': {'text': 'ID', 'width': 50, 'anchor': 'center'},
            'name': {'text': 'Название', 'width': 250, 'anchor': 'w'},
            'price': {'text': 'Цена', 'width': 100, 'anchor': 'e'},
            'category': {'text': 'Категория', 'width': 150, 'anchor': 'w'},
            'in_stock': {'text': 'На складе', 'width': 80, 'anchor': 'center'}
        }

        for col, config in column_config.items():
            self.products_tree.heading(col, text=config['text'])
            self.products_tree.column(col, width=config['width'], anchor=config['anchor'])

        # Полосы прокрутки
        v_scrollbar = ttk.Scrollbar(table_frame, orient='vertical',
                                    command=self.products_tree.yview)
        h_scrollbar = ttk.Scrollbar(table_frame, orient='horizontal',
                                    command=self.products_tree.xview)
        self.products_tree.configure(yscrollcommand=v_scrollbar.set,
                                     xscrollcommand=h_scrollbar.set)

        self.products_tree.grid(row=0, column=0, sticky='nsew')
        v_scrollbar.grid(row=0, column=1, sticky='ns')
        h_scrollbar.grid(row=1, column=0, sticky='ew')

        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        # Привязка событий
        self.products_tree.bind('<Double-1>', self.on_product_double_click)
        self.products_tree.bind('<<TreeviewSelect>>', self.on_product_select)

        # Загрузка данных
        self.load_products()

    def load_categories(self):
        """Загрузка категорий в комбобокс"""
        try:
            categories = self.db.products.get_categories()
            self.category_combo['values'] = ["Все категории"] + categories
        except Exception as e:
            self.update_status(f"Ошибка загрузки категорий: {e}")

    @handle_errors
    def load_products(self):
        """Загрузка товаров в таблицу"""
        for item in self.products_tree.get_children():
            self.products_tree.delete(item)

        try:
            products = self.db.products.get_all()
            for product in products:
                self.products_tree.insert('', 'end', values=(
                    product.id,
                    product.name,
                    f"{product.price:.2f} руб.",
                    product.category,
                    product.in_stock
                ))

            self.update_status(f"Загружено {len(products)} товаров")

        except Exception as e:
            self.update_status(f"Ошибка загрузки товаров: {e}")
            messagebox.showerror("Ошибка", f"Не удалось загрузить товары: {e}")

    def on_product_double_click(self, event):
        """Обработка двойного клика по товару"""
        self.edit_product_dialog()

    def on_product_select(self, event):
        """Обработка выбора товара"""
        selection = self.products_tree.selection()
        if selection:
            item = selection[0]
            product_id = self.products_tree.item(item)['values'][0]
            self.current_product = self.db.products.get(product_id)

    @handle_errors
    def add_product_dialog(self):
        """Диалог добавления товара"""
        dialog = ProductDialog(self.root, self.db)
        self.root.wait_window(dialog.top)
        if dialog.result:
            self.load_products()
            self.load_categories()
            self.update_status("Товар добавлен успешно")

    @handle_errors
    def edit_product_dialog(self):
        """Диалог редактирования товара"""
        if not self.current_product:
            messagebox.showwarning("Внимание", "Выберите товар для редактирования")
            return

        dialog = ProductDialog(self.root, self.db, self.current_product)
        self.root.wait_window(dialog.top)
        if dialog.result:
            self.load_products()
            self.load_categories()
            self.update_status("Данные товара обновлены")

    @handle_errors
    def delete_product(self):
        """Удаление выбранного товара"""
        if not self.current_product:
            messagebox.showwarning("Внимание", "Выберите товар для удаления")
            return

        if messagebox.askyesno("Подтверждение",
                               f"Удалить товар '{self.current_product.name}'?"):
            try:
                success = self.db.products.delete(self.current_product.id)
                if success:
                    self.load_products()
                    self.current_product = None
                    self.update_status("Товар удален")
                else:
                    messagebox.showerror("Ошибка", "Не удалось удалить товар")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось удалить товар: {e}")

    @handle_errors
    def update_stock_dialog(self):
        """Диалог изменения количества на складе"""
        if not self.current_product:
            messagebox.showwarning("Внимание", "Выберите товар для изменения количества")
            return

        dialog = StockDialog(self.root, self.db, self.current_product)
        self.root.wait_window(dialog.top)
        if dialog.result:
            self.load_products()
            self.update_status("Количество товара обновлено")

    def create_analytics_tab(self):
        """Вкладка аналитики и визуализации"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Аналитика")

        # Панель инструментов
        toolbar = ttk.Frame(frame)
        toolbar.pack(fill='x', padx=10, pady=10)

        ttk.Button(toolbar, text="Обновить данные",
                   command=self.update_analytics).pack(side='left', padx=5)

        ttk.Label(toolbar, text="Период:").pack(side='left', padx=(20, 5))
        self.period_var = tk.StringVar(value="30")
        period_combo = ttk.Combobox(toolbar, textvariable=self.period_var,
                                    values=["7", "30", "90"], width=8)
        period_combo.pack(side='left', padx=5)

        # Notebook для графиков
        self.analytics_notebook = ttk.Notebook(frame)
        self.analytics_notebook.pack(fill='both', expand=True, padx=10, pady=5)

        # Создаем вкладки для графиков
        self.create_dynamics_analytics_tab()
        self.create_clients_analytics_tab()
        self.create_network_analytics_tab()

        # Загружаем данные при открытии
        self.update_analytics()

    def create_dynamics_analytics_tab(self):
        """Вкладка динамики заказов (аналитика)"""
        frame = ttk.Frame(self.analytics_notebook)
        self.analytics_notebook.add(frame, text="Динамика")

        # Добавляем прокрутку для графиков
        canvas = tk.Canvas(frame)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Фрейм для графиков
        self.dynamics_frame = scrollable_frame

    def create_clients_analytics_tab(self):
        """Вкладка анализа клиентов (аналитика)"""
        frame = ttk.Frame(self.analytics_notebook)
        self.analytics_notebook.add(frame, text="Клиенты")

        # Добавляем прокрутку
        canvas = tk.Canvas(frame)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.clients_frame = scrollable_frame

    def create_network_analytics_tab(self):
        """Вкладка графа связей (аналитика)"""
        frame = ttk.Frame(self.analytics_notebook)
        self.analytics_notebook.add(frame, text="Связи")

        # Добавляем прокрутку
        canvas = tk.Canvas(frame)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.network_frame = scrollable_frame

    def update_status(self, message: str):
        """Обновление статус бара"""
        timestamp = datetime.now().strftime('%H:%M:%S')
        self.status_var.set(f"[{timestamp}] {message}")

    @handle_errors
    def export_data(self):
        """Экспорт данных в файл"""
        dialog = ExportDialog(self.root, self.db)
        self.root.wait_window(dialog.top)
        if dialog.result:
            self.update_status("Данные успешно экспортированы")

    @handle_errors
    def import_data(self):
        """Импорт данных из файла"""
        dialog = ImportDialog(self.root, self.db)
        self.root.wait_window(dialog.top)
        if dialog.result:
            self.update_status("Данные успешно импортированы")
            self.load_clients()
            self.load_orders()

    @handle_errors
    def backup_database(self):
        """Создание резервной копии базы данных"""
        from shutil import copy2
        import datetime

        backup_dir = Path("backups")
        backup_dir.mkdir(exist_ok=True)

        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = backup_dir / f"backup_{timestamp}.db"

        try:
            copy2(self.db.db_path, backup_file)
            messagebox.showinfo("Успех", f"Резервная копия создана: {backup_file}")
            self.update_status("Резервная копия создана успешно")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось создать резервную копию: {e}")

    @handle_errors
    def restore_database(self):
        """Восстановление базы данных из резервной копии"""
        from tkinter import filedialog
        from shutil import copy2

        file_path = filedialog.askopenfilename(
            title="Выберите файл резервной копии",
            filetypes=[("Database files", "*.db"), ("All files", "*.*")]
        )

        if file_path:
            try:
                copy2(file_path, self.db.db_path)
                messagebox.showinfo("Успех", "База данных восстановлена из резервной копии")
                self.update_status("База данных восстановлена")
                self.load_clients()
                self.load_orders()
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось восстановить базу данных: {e}")

    def show_about(self):
        """Показать информацию о программе"""
        about_text = """Менеджер интернет-магазина
Версия 1.0

Функции:
- Управление клиентами, товарами и заказами
- Экспорт/импорт данных
- Аналитика и отчеты
- Резервное копирование

Разработано на Python с Tkinter"""
        messagebox.showinfo("О программе", about_text)

    @handle_errors
    def apply_order_filters(self):
        """Применение фильтров заказов"""
        date_from = self.date_from_var.get()
        date_to = self.date_to_var.get()
        status = self.status_var.get()

        # Здесь будет логика фильтрации заказов
        self.update_status("Фильтры применены")

    @handle_errors
    def reset_order_filters(self):
        """Сброс фильтров заказов"""
        self.date_from_var.set('')
        self.date_to_var.set('')
        self.status_var.set('')
        self.load_orders()
        self.update_status("Фильтры сброшены")

    @handle_errors
    def create_order_dialog(self):
        """Диалог создания нового заказа"""
        if not self.current_client:
            messagebox.showwarning("Внимание", "Сначала выберите клиента")
            return

        dialog = OrderDialog(self.root, self.db, self.current_client)
        self.root.wait_window(dialog.top)
        if dialog.result:
            self.load_orders()
            self.update_status("Заказ создан успешно")

    @handle_errors
    def view_order_details(self):
        """Просмотр деталей заказа"""
        if not self.current_order:
            messagebox.showwarning("Внимание", "Выберите заказ для просмотра")
            return

        dialog = OrderDetailsDialog(self.root, self.db, self.current_order)
        self.root.wait_window(dialog.top)

    @handle_errors
    def change_order_status(self):
        """Изменение статуса заказа"""
        if not self.current_order:
            messagebox.showwarning("Внимание", "Выберите заказ для изменения статуса")
            return

        dialog = StatusDialog(self.root, self.db, self.current_order)
        self.root.wait_window(dialog.top)
        if dialog.result:
            self.load_orders()
            self.update_status("Статус заказа обновлен")

    @handle_errors
    def delete_order(self):
        """Удаление заказа"""
        if not self.current_order:
            messagebox.showwarning("Внимание", "Выберите заказ для удаления")
            return

        if messagebox.askyesno("Подтверждение",
                               f"Удалить заказ #{self.current_order.id}?"):
            try:
                self.db.orders.delete(self.current_order.id)
                self.load_orders()
                self.current_order = None
                self.update_status("Заказ удален")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось удалить заказ: {e}")

    @handle_errors
    def load_orders(self):
        """Загрузка заказов в таблицу"""
        for item in self.orders_tree.get_children():
            self.orders_tree.delete(item)

        orders = self.db.orders.get_all()
        for order in orders:
            client = self.db.clients.get(order.client_id)
            client_name = client.name if client else "Неизвестный клиент"

            self.orders_tree.insert('', 'end', values=(
                order.id,
                client_name,
                order.order_date.strftime('%d.%m.%Y'),
                order.status.value,
                f"{order.total_amount:.2f} руб.",
                len(order.items)
            ))

    @handle_errors
    def on_order_select(self, event):
        """Обработка выбора заказа"""
        selection = self.orders_tree.selection()
        if selection:
            item = selection[0]
            order_id = self.orders_tree.item(item)['values'][0]
            self.current_order = self.db.orders.get(order_id)

    def setup_orders_interface(self, parent):
        """Настройка интерфейса заказов"""
        # Панель фильтров
        filter_frame = ttk.LabelFrame(parent, text="Фильтры заказов", padding=10)
        filter_frame.pack(fill='x', padx=10, pady=5)

        # Период
        ttk.Label(filter_frame, text="Период:").grid(row=0, column=0, padx=5, sticky='e')
        self.date_from_var = tk.StringVar()
        self.date_to_var = tk.StringVar()

        # Поля для дат с подсказками
        from_entry = ttk.Entry(filter_frame, textvariable=self.date_from_var, width=12)
        from_entry.grid(row=0, column=1, padx=2)
        from_entry.insert(0, "гггг-мм-дд")

        ttk.Label(filter_frame, text="по").grid(row=0, column=2)

        to_entry = ttk.Entry(filter_frame, textvariable=self.date_to_var, width=12)
        to_entry.grid(row=0, column=3, padx=2)
        to_entry.insert(0, "гггг-мм-дд")

        # Статус
        ttk.Label(filter_frame, text="Статус:").grid(row=0, column=4, padx=5, sticky='e')
        self.status_filter_var = tk.StringVar(value="")
        status_combo = ttk.Combobox(filter_frame, textvariable=self.status_filter_var,
                                    values=[""] + [s.value for s in OrderStatus],
                                    width=15, state='readonly')
        status_combo.grid(row=0, column=5, padx=5)

        # Кнопки фильтров
        ttk.Button(filter_frame, text="Применить",
                   command=self.apply_order_filters).grid(row=0, column=6, padx=5)
        ttk.Button(filter_frame, text="Сброс",
                   command=self.reset_order_filters).grid(row=0, column=7, padx=5)
        ttk.Button(filter_frame, text="Обновить",
                   command=self.load_orders).grid(row=0, column=8, padx=5)

        # Панель инструментов
        toolbar = ttk.Frame(parent)
        toolbar.pack(fill='x', padx=10, pady=5)

        ttk.Button(toolbar, text="Новый заказ",
                   command=self.create_order_dialog).pack(side='left', padx=5)
        ttk.Button(toolbar, text="Просмотреть",
                   command=self.view_order_details).pack(side='left', padx=5)
        ttk.Button(toolbar, text="Изменить статус",
                   command=self.change_order_status).pack(side='left', padx=5)
        ttk.Button(toolbar, text="Удалить",
                   command=self.delete_order).pack(side='left', padx=5)

        # Таблица заказов
        self.setup_orders_table(parent)

        # Загружаем заказы при инициализации
        self.load_orders()

    def setup_orders_table(self, parent):
        """Настройка таблицы заказов"""
        table_frame = ttk.Frame(parent)
        table_frame.pack(fill='both', expand=True, padx=10, pady=5)

        columns = ('id', 'client_name', 'order_date', 'status', 'total_amount', 'items_count')
        self.orders_tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=15)

        column_config = {
            'id': {'text': 'ID', 'width': 60, 'anchor': 'center'},
            'client_name': {'text': 'Клиент', 'width': 200, 'anchor': 'w'},
            'order_date': {'text': 'Дата заказа', 'width': 120, 'anchor': 'center'},
            'status': {'text': 'Статус', 'width': 120, 'anchor': 'center'},
            'total_amount': {'text': 'Сумма', 'width': 100, 'anchor': 'e'},
            'items_count': {'text': 'Товаров', 'width': 80, 'anchor': 'center'}
        }

        for col, config in column_config.items():
            self.orders_tree.heading(col, text=config['text'])
            self.orders_tree.column(col, width=config['width'], anchor=config['anchor'])

        # Полосы прокрутки
        v_scrollbar = ttk.Scrollbar(table_frame, orient='vertical',
                                    command=self.orders_tree.yview)
        h_scrollbar = ttk.Scrollbar(table_frame, orient='horizontal',
                                    command=self.orders_tree.xview)
        self.orders_tree.configure(yscrollcommand=v_scrollbar.set,
                                   xscrollcommand=h_scrollbar.set)

        self.orders_tree.grid(row=0, column=0, sticky='nsew')
        v_scrollbar.grid(row=0, column=1, sticky='ns')
        h_scrollbar.grid(row=1, column=0, sticky='ew')

        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        # Привязка событий
        self.orders_tree.bind('<<TreeviewSelect>>', self.on_order_select)
        self.orders_tree.bind('<Double-1>', self.on_order_double_click)

    @handle_errors
    def load_orders(self, filters: Optional[Dict] = None):
        """Загрузка заказов в таблицу"""
        for item in self.orders_tree.get_children():
            self.orders_tree.delete(item)

        try:
            # Получаем заказы с информацией о клиентах
            orders_data = self.db.get_orders_with_details(filters)

            for order_data in orders_data:
                # Форматируем дату
                order_date = order_data.get('order_date', '')
                if isinstance(order_date, str):
                    try:
                        date_obj = datetime.fromisoformat(order_date)
                        formatted_date = date_obj.strftime('%d.%m.%Y')
                    except (ValueError, TypeError):
                        formatted_date = order_date
                else:
                    formatted_date = order_date.strftime('%d.%m.%Y') if hasattr(order_date, 'strftime') else str(
                        order_date)

                # Форматируем сумму
                total_amount = order_data.get('total_amount', 0)
                formatted_amount = f"{float(total_amount):.2f} руб." if total_amount else "0.00 руб."

                # Получаем количество товаров
                items_count = order_data.get('items_count', 0)

                self.orders_tree.insert('', 'end', values=(
                    order_data['id'],
                    order_data.get('client_name', 'Неизвестный клиент'),
                    formatted_date,
                    order_data.get('status', 'неизвестен'),
                    formatted_amount,
                    items_count
                ))

            self.update_status(f"Загружено {len(orders_data)} заказов")

        except Exception as e:
            self.update_status(f"Ошибка загрузки заказов: {e}")
            messagebox.showerror("Ошибка", f"Не удалось загрузить заказы: {e}")

    def on_order_select(self, event):
        """Обработка выбора заказа"""
        selection = self.orders_tree.selection()
        if selection:
            item = selection[0]
            order_id = self.orders_tree.item(item)['values'][0]
            try:
                self.current_order = self.db.orders.get(order_id)
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить заказ: {e}")
                self.current_order = None

    def on_order_double_click(self, event):
        """Обработка двойного клика по заказу"""
        self.view_order_details()

    @handle_errors
    def apply_order_filters(self):
        """Применение фильтров заказов"""
        filters = {}

        status = self.status_filter_var.get()
        date_from = self.date_from_var.get()
        date_to = self.date_to_var.get()

        if status:
            filters['status'] = status

        if date_from and date_from != "гггг-мм-дд":
            filters['date_from'] = date_from

        if date_to and date_to != "гггг-мм-дд":
            filters['date_to'] = date_to

        self.load_orders(filters)
        self.update_status("Фильтры применены")

    @handle_errors
    def reset_order_filters(self):
        """Сброс фильтров заказов"""
        self.date_from_var.set('')
        self.date_to_var.set('')
        self.status_filter_var.set('')
        self.load_orders()
        self.update_status("Фильтры сброшены")

    @handle_errors
    def create_order_dialog(self):
        """Диалог создания нового заказа"""
        if not self.current_client:
            # Если клиент не выбран, показываем сообщение
            messagebox.showwarning("Внимание",
                                   "Сначала выберите клиента во вкладке 'Клиенты'")
            # Переключаемся на вкладку клиентов
            self.notebook.select(0)
            return

        dialog = OrderDialog(self.root, self.db, self.current_client)
        self.root.wait_window(dialog.top)
        if dialog.result:
            self.load_orders()
            self.update_status("Заказ создан успешно")

    @handle_errors
    def view_order_details(self):
        """Просмотр деталей заказа"""
        if not self.current_order:
            messagebox.showwarning("Внимание", "Выберите заказ для просмотра")
            return

        dialog = OrderDetailsDialog(self.root, self.db, self.current_order)
        self.root.wait_window(dialog.top)

    @handle_errors
    def change_order_status(self):
        """Изменение статуса заказа"""
        if not self.current_order:
            messagebox.showwarning("Внимание", "Выберите заказ для изменения статуса")
            return

        dialog = StatusDialog(self.root, self.db, self.current_order)
        self.root.wait_window(dialog.top)
        if dialog.result:
            self.load_orders()
            self.update_status("Статус заказа обновлен")

    @handle_errors
    def delete_order(self):
        """Удаление заказа"""
        if not self.current_order:
            messagebox.showwarning("Внимание", "Выберите заказ для удаления")
            return

        if messagebox.askyesno("Подтверждение",
                               f"Удалить заказ #{self.current_order.id}?"):
            try:
                success = self.db.orders.delete(self.current_order.id)
                if success:
                    self.load_orders()
                    self.current_order = None
                    self.update_status("Заказ удален")
                else:
                    messagebox.showerror("Ошибка", "Не удалось удалить заказ")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось удалить заказ: {e}")

    def create_analytics_tab(self):
        """Вкладка аналитики и визуализации"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Аналитика")

        # Панель инструментов
        toolbar = ttk.Frame(frame)
        toolbar.pack(fill='x', padx=10, pady=10)

        ttk.Button(toolbar, text="Обновить данные",
                   command=self.update_analytics).pack(side='left', padx=5)

        ttk.Label(toolbar, text="Период:").pack(side='left', padx=(20, 5))
        self.period_var = tk.StringVar(value="30")
        period_combo = ttk.Combobox(toolbar, textvariable=self.period_var,
                                    values=["7", "30", "90"], width=8)
        period_combo.pack(side='left', padx=5)

        # Notebook для графиков - создаем здесь!
        self.analytics_notebook = ttk.Notebook(frame)
        self.analytics_notebook.pack(fill='both', expand=True, padx=10, pady=5)

        # Создаем вкладки для графиков
        self.create_dynamics_tab()
        self.create_clients_analytics_tab()
        self.create_network_tab()

        # Загружаем данные при открытии
        self.update_analytics()

    def create_clients_analytics_tab(self):
        """Вкладка анализа клиентов"""
        frame = ttk.Frame(self.analytics_notebook)
        self.analytics_notebook.add(frame, text="Клиенты")

        # Добавляем прокрутку
        canvas = tk.Canvas(frame)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.clients_frame = scrollable_frame

    def create_dynamics_tab(self):
        """Вкладка динамики заказов"""
        frame = ttk.Frame(self.analytics_notebook)
        self.analytics_notebook.add(frame, text="Динамика")

        # Добавляем прокрутку для графиков
        canvas = tk.Canvas(frame)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Фрейм для графиков
        self.dynamics_frame = scrollable_frame

    def create_network_tab(self):
        """Вкладка графа связей"""
        frame = ttk.Frame(self.analytics_notebook)
        self.analytics_notebook.add(frame, text="Связи")

        # Добавляем прокрутку
        canvas = tk.Canvas(frame)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.network_frame = scrollable_frame

    @handle_errors
    def update_analytics(self):
        """Обновление всех графиков аналитики"""
        try:
            self.update_dynamics_charts()
            self.update_clients_charts()
            self.update_network_chart()
            self.update_status("Данные аналитики обновлены")
        except Exception as e:
            self.update_status(f"Ошибка обновления аналитики: {e}")

            messagebox.showerror("Ошибка", f"Не удалось обновить аналитику: {e}")

    def update_dynamics_charts(self):
        """Обновление графиков динамики"""
        if not self.dynamics_frame:
            return

        # Очищаем фрейм
        for widget in self.dynamics_frame.winfo_children():
            widget.destroy()

        try:
            # График выручки
            revenue_fig = self.analyzer.create_revenue_chart()
            if revenue_fig:
                revenue_canvas = FigureCanvasTkAgg(revenue_fig, self.dynamics_frame)
                revenue_canvas.draw()
                revenue_canvas.get_tk_widget().pack(fill='both', expand=True, pady=5, padx=10)

            # График заказов
            orders_fig = self.analyzer.create_orders_chart()
            if orders_fig:
                orders_canvas = FigureCanvasTkAgg(orders_fig, self.dynamics_frame)
                orders_canvas.draw()
                orders_canvas.get_tk_widget().pack(fill='both', expand=True, pady=5, padx=10)

        except Exception as e:
            ttk.Label(self.dynamics_frame, text=f"Ошибка загрузки графиков динамики: {e}",
                      foreground='red').pack(pady=20)

    def update_clients_charts(self):
        """Обновление графиков клиентов"""
        if not self.clients_frame:
            return

        for widget in self.clients_frame.winfo_children():
            widget.destroy()

        try:
            # Топ клиентов
            clients_fig = self.analyzer.create_top_clients_chart()
            if clients_fig:
                clients_canvas = FigureCanvasTkAgg(clients_fig, self.clients_frame)
                clients_canvas.draw()
                clients_canvas.get_tk_widget().pack(fill='both', expand=True, padx=10, pady=5)
            else:
                ttk.Label(self.clients_frame, text="Недостаточно данных о клиентах",
                          foreground='gray').pack(pady=50)

        except Exception as e:
            ttk.Label(self.clients_frame, text=f"Ошибка загрузки графиков клиентов: {e}",
                      foreground='red').pack(pady=20)

    def update_network_chart(self):
        """Обновление графа связей"""
        if not self.network_frame:
            return

        for widget in self.network_frame.winfo_children():
            widget.destroy()

        try:
            # Граф связей
            network_fig = self.analyzer.create_network_graph()
            if network_fig:
                network_canvas = FigureCanvasTkAgg(network_fig, self.network_frame)
                network_canvas.draw()
                network_canvas.get_tk_widget().pack(fill='both', expand=True, padx=10, pady=5)
            else:
                ttk.Label(self.network_frame, text="Недостаточно данных для построения графа связей",
                          foreground='gray').pack(pady=50)

        except Exception as e:
            ttk.Label(self.network_frame, text=f"Ошибка построения графа: {e}",
                      foreground='red').pack(pady=20)


class ProductDialog:
    """Диалоговое окно для работы с товаром"""

    def __init__(self, parent, db: Database, product: Product = None):
        self.db = db
        self.product = product
        self.result = False

        self.top = tk.Toplevel(parent)
        self.top.title("Добавить товар" if not product else "Редактировать товар")
        self.top.geometry("500x400")
        self.top.resizable(False, False)
        self.top.transient(parent)
        self.top.grab_set()

        self.setup_widgets()
        if product:
            self.load_product_data()

    def setup_widgets(self):
        """Настройка виджетов формы"""
        main_frame = ttk.Frame(self.top, padding=20)
        main_frame.pack(fill='both', expand=True)

        # Поле названия
        ttk.Label(main_frame, text="Название *:").grid(row=0, column=0, sticky='e', pady=5, padx=5)
        self.name_var = tk.StringVar()
        name_entry = ttk.Entry(main_frame, textvariable=self.name_var, width=40)
        name_entry.grid(row=0, column=1, pady=5, padx=5, sticky='ew')

        # Поле цены
        ttk.Label(main_frame, text="Цена *:").grid(row=1, column=0, sticky='e', pady=5, padx=5)
        self.price_var = tk.StringVar()
        price_entry = ttk.Entry(main_frame, textvariable=self.price_var, width=40)
        price_entry.grid(row=1, column=1, pady=5, padx=5, sticky='ew')

        # Поле категории
        ttk.Label(main_frame, text="Категория:").grid(row=2, column=0, sticky='e', pady=5, padx=5)
        self.category_var = tk.StringVar()
        category_entry = ttk.Entry(main_frame, textvariable=self.category_var, width=40)
        category_entry.grid(row=2, column=1, pady=5, padx=5, sticky='ew')

        # Поле количества на складе
        ttk.Label(main_frame, text="На складе *:").grid(row=3, column=0, sticky='e', pady=5, padx=5)
        self.stock_var = tk.StringVar(value="0")
        stock_entry = ttk.Entry(main_frame, textvariable=self.stock_var, width=40)
        stock_entry.grid(row=3, column=1, pady=5, padx=5, sticky='ew')

        # Подсказки
        hint_frame = ttk.Frame(main_frame)
        hint_frame.grid(row=4, column=0, columnspan=2, pady=10, sticky='w')
        ttk.Label(hint_frame, text="* - обязательные поля",
                  font=('Arial', 8), foreground='gray').pack(anchor='w')

        # Кнопки
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=5, column=0, columnspan=2, pady=20)

        ttk.Button(button_frame, text="Сохранить",
                   command=self.save_product).pack(side='left', padx=10)
        ttk.Button(button_frame, text="Отмена",
                   command=self.top.destroy).pack(side='left', padx=10)

        main_frame.grid_columnconfigure(1, weight=1)
        name_entry.focus()

    def load_product_data(self):
        """Загрузка данных товара в форму"""
        self.name_var.set(self.product.name)
        self.price_var.set(str(self.product.price))
        self.category_var.set(self.product.category)
        self.stock_var.set(str(self.product.in_stock))

    @handle_errors
    def save_product(self):
        """Сохранение товара"""
        product_data = {
            'name': self.name_var.get().strip(),
            'price': self.price_var.get().strip(),
            'category': self.category_var.get().strip(),
            'in_stock': self.stock_var.get().strip()
        }

        # Валидация
        if not product_data['name']:
            messagebox.showerror("Ошибка", "Название обязательно для заполнения")
            return

        try:
            price = float(product_data['price'])
            if price <= 0:
                messagebox.showerror("Ошибка", "Цена должна быть положительной")
                return
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректную цену")
            return

        try:
            in_stock = int(product_data['in_stock'])
            if in_stock < 0:
                messagebox.showerror("Ошибка", "Количество не может быть отрицательным")
                return
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректное количество")
            return

        try:
            if self.product:
                # Редактирование существующего товара
                self.product.name = product_data['name']
                self.product.price = price
                self.product.category = product_data['category']
                self.product.in_stock = in_stock
                self.product.validate()
                success = self.db.products.update(self.product)
                if not success:
                    raise Exception("Не удалось обновить товар")
            else:
                # Создание нового товара
                new_product = Product(
                    name=product_data['name'],
                    price=price,
                    category=product_data['category'],
                    in_stock=in_stock
                )
                new_product.validate()
                self.db.products.add(new_product)

            self.result = True
            self.top.destroy()

        except ValueError as e:
            messagebox.showerror("Ошибка валидации", str(e))
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить товар: {e}")


class StockDialog:
    """Диалог изменения количества товара на складе"""

    def __init__(self, parent, db: Database, product: Product):
        self.db = db
        self.product = product
        self.result = False

        self.top = tk.Toplevel(parent)
        self.top.title(f"Изменение количества - {product.name}")
        self.top.geometry("400x200")
        self.top.resizable(False, False)
        self.top.transient(parent)
        self.top.grab_set()

        self.setup_widgets()

    def setup_widgets(self):
        """Настройка виджетов диалога"""
        main_frame = ttk.Frame(self.top, padding=20)
        main_frame.pack(fill='both', expand=True)

        # Информация о товаре
        ttk.Label(main_frame, text=f"Товар: {self.product.name}",
                  font=('Arial', 10, 'bold')).pack(pady=5)
        ttk.Label(main_frame, text=f"Текущее количество: {self.product.in_stock}").pack(pady=2)

        # Поле для нового количества
        ttk.Label(main_frame, text="Новое количество:").pack(pady=10)
        self.new_stock_var = tk.StringVar(value=str(self.product.in_stock))
        stock_entry = ttk.Entry(main_frame, textvariable=self.new_stock_var, width=20, justify='center')
        stock_entry.pack(pady=5)
        stock_entry.select_range(0, tk.END)
        stock_entry.focus()

        # Кнопки
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=20)

        ttk.Button(button_frame, text="Сохранить",
                   command=self.update_stock).pack(side='left', padx=10)
        ttk.Button(button_frame, text="Отмена",
                   command=self.top.destroy).pack(side='left', padx=10)

    @handle_errors
    def update_stock(self):
        """Обновление количества на складе"""
        try:
            new_stock = int(self.new_stock_var.get())
            if new_stock < 0:
                messagebox.showerror("Ошибка", "Количество не может быть отрицательным")
                return

            success = self.db.products.update_stock(self.product.id, new_stock)
            if success:
                self.product.in_stock = new_stock
                self.result = True
                self.top.destroy()
            else:
                messagebox.showerror("Ошибка", "Не удалось обновить количество")

        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректное количество")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось обновить количество: {e}")

class ExportDialog:
    """Диалог экспорта данных"""
    def __init__(self, parent, db: Database):
        self.db = db
        self.result = False
        self.top = tk.Toplevel(parent)
        self.top.title("Экспорт данных")
        self.top.geometry("500x450")
        self.top.resizable(False, False)
        self.top.transient(parent)
        self.top.grab_set()

        self.setup_widgets()

    def setup_widgets(self):
        """Настройка виджетов диалога"""
        # Главный фрейм с прокруткой
        main_frame = ttk.Frame(self.top, padding=20)
        main_frame.pack(fill='both', expand=True)

        # Заголовок
        title_label = ttk.Label(main_frame, text="Экспорт данных",
                               font=('Arial', 14, 'bold'))
        title_label.pack(pady=(0, 30))

        # Тип данных
        data_frame = ttk.LabelFrame(main_frame, text="Тип данных", padding=10)
        data_frame.pack(fill='x', pady=10)

        self.data_type_var = tk.StringVar(value='clients')
        data_types = [('Клиенты', 'clients'), ('Товары', 'products'), ('Заказы', 'orders')]

        for text, value in data_types:
            ttk.Radiobutton(data_frame, text=text, value=value,
                           variable=self.data_type_var).pack(anchor='w', pady=5, padx=10)

        # Формат
        format_frame = ttk.LabelFrame(main_frame, text="Формат файла", padding=10)
        format_frame.pack(fill='x', pady=10)

        self.format_var = tk.StringVar(value='json')
        formats = [('JSON (.json)', 'json'), ('CSV (.csv)', 'csv')]

        for text, value in formats:
            ttk.Radiobutton(format_frame, text=text, value=value,
                           variable=self.format_var).pack(anchor='w', pady=5, padx=10)

        # Кнопки с позиционированием внизу окна
        button_frame = ttk.Frame(self.top)
        button_frame.place(relx=0.5, rely=0.9, anchor='center', width=300, height=50)

        ttk.Button(button_frame, text="Отмена",
                  command=self.top.destroy, width=12).pack(side='right', padx=10)
        ttk.Button(button_frame, text="Экспорт",
                  command=self.do_export, width=12).pack(side='right', padx=10)

    @handle_errors
    def do_export(self):
        """Выполнение экспорта"""
        from tkinter import filedialog
        import os

        data_type = self.data_type_var.get()
        file_format = self.format_var.get()

        file_ext = '.json' if file_format == 'json' else '.csv'
        default_name = f"{data_type}_export{file_ext}"

        export_dir = "exports"
        os.makedirs(export_dir, exist_ok=True)

        file_path = filedialog.asksaveasfilename(
            title="Сохранить как",
            initialdir=export_dir,
            initialfile=default_name,
            defaultextension=file_ext,
            filetypes=[
                (f"{file_format.upper()} files", f"*{file_ext}"),
                ("All files", "*.*")
            ]
        )

        if file_path:
            try:
                if file_format == 'json':
                    self.db.export_to_json(data_type, file_path)
                else:
                    self.db.export_to_csv(data_type, file_path)

                self.result = True
                messagebox.showinfo("Успех", f"Данные экспортированы в:\n{os.path.basename(file_path)}")
                self.top.destroy()

            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось экспортировать данные: {e}")

class ImportDialog:
    """Диалог импорта данных"""
    def __init__(self, parent, db: Database):
        self.db = db
        self.result = False
        self.top = tk.Toplevel(parent)
        self.top.title("Импорт данных")
        self.top.geometry("500x450")
        self.top.resizable(False, False)
        self.top.transient(parent)
        self.top.grab_set()

        self.setup_widgets()

    def setup_widgets(self):
        """Настройка виджетов диалога"""
        # Главный фрейм
        main_frame = ttk.Frame(self.top, padding=20)
        main_frame.pack(fill='both', expand=True)

        # Заголовок
        title_label = ttk.Label(main_frame, text="Импорт данных",
                               font=('Arial', 14, 'bold'))
        title_label.pack(pady=(0, 5))

        # Тип данных
        data_frame = ttk.LabelFrame(main_frame, text="Тип данных", padding=10)
        data_frame.pack(fill='x', pady=10)

        self.data_type_var = tk.StringVar(value='clients')
        data_types = [('Клиенты', 'clients'), ('Товары', 'products'), ('Заказы', 'orders')]

        for text, value in data_types:
            ttk.Radiobutton(data_frame, text=text, value=value,
                           variable=self.data_type_var).pack(anchor='w', pady=5, padx=10)

        # Формат
        format_frame = ttk.LabelFrame(main_frame, text="Формат файла", padding=10)
        format_frame.pack(fill='x', pady=10)

        self.format_var = tk.StringVar(value='json')
        formats = [('JSON (.json)', 'json'), ('CSV (.csv)', 'csv')]

        for text, value in formats:
            ttk.Radiobutton(format_frame, text=text, value=value,
                           variable=self.format_var).pack(anchor='w', pady=5, padx=10)

        # Информационное сообщение
        info_frame = ttk.LabelFrame(main_frame, text="Информация", padding=0)
        info_frame.pack(fill='x', pady=0)

        info_text = "Импорт CSV доступен только для клиентов и товаров. Для заказов используйте JSON формат."
        info_label = ttk.Label(info_frame, text=info_text,
                              font=('Arial', 9), foreground='gray',
                              wraplength=450, justify='left')
        info_label.pack(anchor='w', padx=5, pady=5)

        # Кнопки с позиционированием внизу окна
        button_frame = ttk.Frame(self.top)
        button_frame.place(relx=0.5, rely=0.92, anchor='center', width=300, height=50)

        ttk.Button(button_frame, text="Отмена",
                  command=self.top.destroy, width=12).pack(side='right', padx=10)
        ttk.Button(button_frame, text="Импорт",
                  command=self.do_import, width=12).pack(side='right', padx=10)

    @handle_errors
    def do_import(self):
        """Выполнение импорта"""
        from tkinter import filedialog

        data_type = self.data_type_var.get()
        file_format = self.format_var.get()

        file_ext = '.json' if file_format == 'json' else '.csv'

        file_path = filedialog.askopenfilename(
            title="Выберите файл для импорта",
            filetypes=[
                (f"{file_format.upper()} files", f"*{file_ext}"),
                ("All files", "*.*")
            ]
        )

        if file_path:
            try:
                if file_format == 'json':
                    self.db.import_from_json(data_type, file_path)
                    message = "Данные импортированы из JSON"
                else:
                    if data_type == 'orders':
                        messagebox.showwarning("Ошибка", "Импорт заказов в CSV не поддерживается")
                        return
                    messagebox.showinfo("Информация", "Импорт CSV будет добавлен позже")
                    return

                self.result = True
                messagebox.showinfo("Успех", f"{message}:\n{os.path.basename(file_path)}")
                self.top.destroy()

            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось импортировать данные: {e}")


class ClientDialog:
    """Диалоговое окно для работы с клиентом"""

    def __init__(self, parent, db: Database, client: Client = None):
        self.db = db
        self.client = client
        self.result = False

        self.top = tk.Toplevel(parent)
        self.top.title("Добавить клиента" if not client else "Редактировать клиента")
        self.top.geometry("500x400")
        self.top.resizable(False, False)
        self.top.transient(parent)
        self.top.grab_set()

        self.setup_widgets()
        if client:
            self.load_client_data()

    def setup_widgets(self):
        """Настройка виджетов формы"""
        main_frame = ttk.Frame(self.top, padding=20)
        main_frame.pack(fill='both', expand=True)

        ttk.Label(main_frame, text="ФИО *:").grid(row=0, column=0, sticky='e', pady=5, padx=5)
        self.name_var = tk.StringVar()
        name_entry = ttk.Entry(main_frame, textvariable=self.name_var, width=40)
        name_entry.grid(row=0, column=1, pady=5, padx=5, sticky='ew')

        ttk.Label(main_frame, text="Email:").grid(row=1, column=0, sticky='e', pady=5, padx=5)
        self.email_var = tk.StringVar()
        email_entry = ttk.Entry(main_frame, textvariable=self.email_var, width=40)
        email_entry.grid(row=1, column=1, pady=5, padx=5, sticky='ew')

        ttk.Label(main_frame, text="Телефон:").grid(row=2, column=0, sticky='e', pady=5, padx=5)
        self.phone_var = tk.StringVar()
        phone_entry = ttk.Entry(main_frame, textvariable=self.phone_var, width=40)
        phone_entry.grid(row=2, column=1, pady=5, padx=5, sticky='ew')

        ttk.Label(main_frame, text="Адрес:").grid(row=3, column=0, sticky='ne', pady=5, padx=5)
        self.address_text = scrolledtext.ScrolledText(main_frame, width=30, height=4)
        self.address_text.grid(row=3, column=1, pady=5, padx=5, sticky='ew')

        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=4, column=0, columnspan=2, pady=20)

        ttk.Button(button_frame, text="Сохранить",
                   command=self.save_client).pack(side='left', padx=10)
        ttk.Button(button_frame, text="Отмена",
                   command=self.top.destroy).pack(side='left', padx=10)

        main_frame.grid_columnconfigure(1, weight=1)
        name_entry.focus()

    def load_client_data(self):
        """Загрузка данных клиента в форму"""
        self.name_var.set(self.client.name)
        self.email_var.set(self.client.email)
        self.phone_var.set(self.client.phone)
        self.address_text.delete(1.0, tk.END)
        self.address_text.insert(1.0, self.client.address)

    @handle_errors
    def save_client(self):
        """Сохранение клиента"""
        client_data = {
            'name': self.name_var.get().strip(),
            'email': self.email_var.get().strip(),
            'phone': self.phone_var.get().strip(),
            'address': self.address_text.get(1.0, tk.END).strip()
        }

        if not client_data['name']:
            messagebox.showerror("Ошибка", "ФИО обязательно для заполнения")
            return

        try:
            if self.client:
                self.client.name = client_data['name']
                self.client.email = client_data['email']
                self.client.phone = client_data['phone']
                self.client.address = client_data['address']
                self.client.validate()
                self.db.clients.update(self.client)
            else:
                new_client = Client(
                    name=client_data['name'],
                    email=client_data['email'],
                    phone=client_data['phone'],
                    address=client_data['address']
                )
                new_client.validate()
                self.db.clients.add(new_client)

            self.result = True
            self.top.destroy()

        except ValueError as e:
            messagebox.showerror("Ошибка валидации", str(e))
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить клиента: {e}")


class OrderDetailsDialog:
    """Диалог просмотра деталей заказа"""

    def __init__(self, parent, db: Database, order: Order):
        self.db = db
        self.order = order
        self.top = tk.Toplevel(parent)
        self.top.title(f"Детали заказа #{order.id}")
        self.top.geometry("600x500")
        self.top.minsize(500, 400)

        self.setup_widgets()

    def setup_widgets(self):
        """Настройка виджетов диалога"""
        main_frame = ttk.Frame(self.top, padding=20)
        main_frame.pack(fill='both', expand=True)

        info_frame = ttk.LabelFrame(main_frame, text="Информация о заказе", padding=10)
        info_frame.pack(fill='x', pady=5)

        client = self.db.clients.get(self.order.client_id)
        client_info = f"{client.name} ({client.email})" if client else "Неизвестный клиент"

        info_data = [
            ("Номер заказа:", self.order.id),
            ("Клиент:", client_info),
            ("Дата заказа:", self.order.order_date.strftime('%d.%m.%Y %H:%M')),
            ("Статус:", self.order.status.value),
            ("Общая сумма:", f"{self.order.total_amount:.2f} руб.")
        ]

        for i, (label, value) in enumerate(info_data):
            ttk.Label(info_frame, text=label, font=('Arial', 9, 'bold')).grid(row=i, column=0, sticky='e', padx=5,
                                                                              pady=2)
            ttk.Label(info_frame, text=value).grid(row=i, column=1, sticky='w', padx=5, pady=2)

        items_frame = ttk.LabelFrame(main_frame, text="Товары в заказе", padding=10)
        items_frame.pack(fill='both', expand=True, pady=5)

        columns = ('product', 'quantity', 'price', 'total')
        tree = ttk.Treeview(items_frame, columns=columns, show='headings', height=8)

        for col in columns:
            tree.heading(col, text=col.capitalize())
            tree.column(col, width=100)

        for item in self.order.items:
            product = self.db.products.get(item.product_id)
            product_name = product.name if product else f"Товар #{item.product_id}"
            total = item.price * item.quantity

            tree.insert('', 'end', values=(
                product_name,
                item.quantity,
                f"{item.price:.2f} руб.",
                f"{total:.2f} руб."
            ))

        scrollbar = ttk.Scrollbar(items_frame, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)

        tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        ttk.Button(main_frame, text="Закрыть",
                   command=self.top.destroy).pack(pady=10)


class StatusDialog:
    """Диалог изменения статуса заказа"""

    def __init__(self, parent, db: Database, order: Order):
        self.db = db
        self.order = order
        self.result = False
        self.top = tk.Toplevel(parent)
        self.top.title(f"Изменение статуса заказа #{order.id}")
        self.top.geometry("300x200")
        self.top.resizable(False, False)
        self.top.transient(parent)
        self.top.grab_set()

        self.setup_widgets()

    def setup_widgets(self):
        """Настройка виджетов диалога"""
        main_frame = ttk.Frame(self.top, padding=20)
        main_frame.pack(fill='both', expand=True)

        ttk.Label(main_frame, text="Выберите новый статус:").pack(pady=10)

        self.status_var = tk.StringVar(value=self.order.status.value)
        status_combo = ttk.Combobox(main_frame, textvariable=self.status_var,
                                    values=[s.value for s in OrderStatus], state='readonly')
        status_combo.pack(pady=10)

        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=20)

        ttk.Button(button_frame, text="Сохранить",
                   command=self.save_status).pack(side='left', padx=10)
        ttk.Button(button_frame, text="Отмена",
                   command=self.top.destroy).pack(side='left', padx=10)

    @handle_errors
    def save_status(self):
        """Сохранение нового статуса"""
        new_status = OrderStatus(self.status_var.get())

        try:
            self.order.status = new_status
            self.db.orders.update(self.order)
            self.result = True
            self.top.destroy()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось изменить статус: {e}")


class OrderDialog:
    """Диалог создания заказа"""

    def __init__(self, parent, db: Database, client: Client):
        self.db = db
        self.client = client
        self.order = Order(client_id=client.id)
        self.result = False

        self.top = tk.Toplevel(parent)
        self.top.title(f"Новый заказ для {client.name}")
        self.top.geometry("800x800")
        self.top.minsize(800, 800)

        self.setup_widgets()

    def setup_widgets(self):
        """Настройка виджетов диалога"""
        main_frame = ttk.Frame(self.top, padding=15)
        main_frame.pack(fill='both', expand=True)

        # Информация о клиенте
        info_frame = ttk.LabelFrame(main_frame, text="Информация о клиенте", padding=10)
        info_frame.pack(fill='x', pady=5)

        ttk.Label(info_frame, text=f"Клиент: {self.client.name}",
                  font=('Arial', 10, 'bold')).pack(anchor='w', pady=2)
        ttk.Label(info_frame, text=f"Email: {self.client.email}").pack(anchor='w', pady=1)
        ttk.Label(info_frame, text=f"Телефон: {self.client.phone}").pack(anchor='w', pady=1)
        ttk.Label(info_frame, text=f"Адрес: {self.client.address}").pack(anchor='w', pady=1)

        # Выбор товаров
        products_frame = ttk.LabelFrame(main_frame, text="Выбор товаров", padding=10)
        products_frame.pack(fill='both', expand=True, pady=5)

        # Таблица доступных товаров
        columns = ('id', 'name', 'price', 'category', 'in_stock')
        self.products_tree = ttk.Treeview(products_frame, columns=columns, show='headings', height=8)

        column_config = {
            'id': {'text': 'ID', 'width': 50},
            'name': {'text': 'Название', 'width': 200},
            'price': {'text': 'Цена', 'width': 80},
            'category': {'text': 'Категория', 'width': 120},
            'in_stock': {'text': 'На складе', 'width': 80}
        }

        for col, config in column_config.items():
            self.products_tree.heading(col, text=config['text'])
            self.products_tree.column(col, width=config['width'])

        # Загружаем товары
        self.load_products()

        # Поля для количества
        quantity_frame = ttk.Frame(products_frame)
        quantity_frame.pack(fill='x', pady=5)

        ttk.Label(quantity_frame, text="Количество:").pack(side='left', padx=5)
        self.quantity_var = tk.StringVar(value="1")
        quantity_entry = ttk.Entry(quantity_frame, textvariable=self.quantity_var, width=10)
        quantity_entry.pack(side='left', padx=5)

        ttk.Button(quantity_frame, text="Добавить товар",
                   command=self.add_product_to_order).pack(side='left', padx=10)

        # Таблица выбранных товаров
        selected_frame = ttk.LabelFrame(main_frame, text="Выбранные товары", padding=10)
        selected_frame.pack(fill='x', pady=5)

        selected_columns = ('name', 'quantity', 'price', 'total')
        self.selected_tree = ttk.Treeview(selected_frame, columns=selected_columns, show='headings', height=4)

        for col in selected_columns:
            self.selected_tree.heading(col, text=col.capitalize())
            self.selected_tree.column(col, width=100)

        # Итоговая сумма
        total_frame = ttk.Frame(main_frame)
        total_frame.pack(fill='x', pady=5)

        ttk.Label(total_frame, text="Итоговая сумма:",
                  font=('Arial', 10, 'bold')).pack(side='left')
        self.total_var = tk.StringVar(value="0.00 руб.")
        ttk.Label(total_frame, textvariable=self.total_var,
                  font=('Arial', 10, 'bold')).pack(side='left', padx=10)

        # Кнопки
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill='x', pady=10)

        ttk.Button(button_frame, text="Создать заказ",
                   command=self.create_order).pack(side='right', padx=5)
        ttk.Button(button_frame, text="Отмена",
                   command=self.top.destroy).pack(side='right', padx=5)

        # Полосы прокрутки для таблиц
        v_scroll1 = ttk.Scrollbar(products_frame, orient='vertical', command=self.products_tree.yview)
        self.products_tree.configure(yscrollcommand=v_scroll1.set)

        v_scroll2 = ttk.Scrollbar(selected_frame, orient='vertical', command=self.selected_tree.yview)
        self.selected_tree.configure(yscrollcommand=v_scroll2.set)

        self.products_tree.pack(side='left', fill='both', expand=True)
        v_scroll1.pack(side='right', fill='y')

        self.selected_tree.pack(side='left', fill='both', expand=True)
        v_scroll2.pack(side='right', fill='y')

    def load_products(self):
        """Загрузка товаров в таблицу"""
        for item in self.products_tree.get_children():
            self.products_tree.delete(item)

        products = self.db.products.get_all()
        for product in products:
            self.products_tree.insert('', 'end', values=(
                product.id,
                product.name,
                f"{product.price:.2f} руб.",
                product.category,
                product.in_stock
            ))

    def add_product_to_order(self):
        """Добавление товара в заказ"""
        selection = self.products_tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите товар")
            return

        try:
            quantity = int(self.quantity_var.get())
            if quantity <= 0:
                messagebox.showwarning("Внимание", "Количество должно быть положительным")
                return

            item = selection[0]
            values = self.products_tree.item(item)['values']
            product_id = values[0]
            product_name = values[1]
            price = float(values[2].replace(' руб.', '').replace(' ', ''))

            # Проверяем наличие на складе
            in_stock = values[4]
            if quantity > in_stock:
                messagebox.showwarning("Внимание", f"Недостаточно товара на складе. Доступно: {in_stock}")
                return

            # Добавляем в заказ
            order_item = OrderItem(
                product_id=product_id,
                quantity=quantity,
                price=price
            )
            self.order.add_item(order_item)

            # Добавляем в таблицу выбранных товаров
            total = price * quantity
            self.selected_tree.insert('', 'end', values=(
                product_name,
                quantity,
                f"{price:.2f} руб.",
                f"{total:.2f} руб."
            ))

            # Обновляем итоговую сумму
            self.order.calculate_total()
            self.total_var.set(f"{self.order.total_amount:.2f} руб.")

            # Сбрасываем количество
            self.quantity_var.set("1")

        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректное количество")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось добавить товар: {e}")

    @handle_errors
    def create_order(self):
        """Создание заказа"""
        if not self.order.items:
            messagebox.showwarning("Внимание", "Добавьте хотя бы один товар в заказ")
            return

        try:
            order_id = self.db.orders.add(self.order)
            self.result = True
            messagebox.showinfo("Успех", f"Заказ #{order_id} создан успешно")
            self.top.destroy()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось создать заказ: {e}")