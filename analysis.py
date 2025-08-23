import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import networkx as nx
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
import numpy as np
from db import Database
from models import Client, Order, Product
import matplotlib

matplotlib.use('TkAgg')  # Важно для работы с Tkinter

class DataAnalyzer:
    def __init__(self, db: Database):
        self.db = db

    def get_top_clients_by_orders(self, limit: int = 5) -> pd.DataFrame:
        """Топ клиентов по количеству заказов"""
        try:
            orders = self.db.orders.get_all()
            clients = self.db.clients.get_all()

            if not orders or not clients:
                return pd.DataFrame()

            # Создаем DataFrame
            orders_data = []
            for order in orders:
                orders_data.append({
                    'client_id': order.client_id,
                    'order_date': order.order_date,
                    'total_amount': order.total_amount
                })

            df_orders = pd.DataFrame(orders_data)

            # Группируем по клиентам
            client_stats = df_orders.groupby('client_id').agg(
                order_count=('client_id', 'count'),
                total_spent=('total_amount', 'sum')
            ).reset_index()

            # Добавляем информацию о клиентах
            clients_data = []
            for client in clients:
                clients_data.append({
                    'client_id': client.id,
                    'name': client.name,
                    'city': self._extract_city(client.address)
                })

            df_clients = pd.DataFrame(clients_data)

            # Объединяем и сортируем
            result = pd.merge(client_stats, df_clients, on='client_id')
            result = result.sort_values('order_count', ascending=False).head(limit)

            return result

        except Exception as e:
            print(f"Ошибка анализа топ клиентов: {e}")
            return pd.DataFrame()

    def get_orders_dynamics(self, days: int = 30) -> pd.DataFrame:
        """Динамика заказов по датам"""
        try:
            orders = self.db.orders.get_all()

            if not orders:
                return pd.DataFrame()

            orders_data = []
            for order in orders:
                orders_data.append({
                    'order_date': order.order_date,
                    'total_amount': order.total_amount
                })

            df = pd.DataFrame(orders_data)

            # Преобразуем даты
            df['order_date'] = pd.to_datetime(df['order_date'])
            df['date'] = df['order_date'].dt.date

            # Группируем по дате
            daily_orders = df.groupby('date').agg(
                order_count=('date', 'count'),
                daily_revenue=('total_amount', 'sum')
            ).reset_index()

            # Заполняем пропущенные даты
            date_range = pd.date_range(
                start=datetime.now().date() - timedelta(days=days),
                end=datetime.now().date()
            )

            full_range = pd.DataFrame({'date': date_range.date})
            result = pd.merge(full_range, daily_orders, on='date', how='left')
            result = result.fillna({'order_count': 0, 'daily_revenue': 0})

            return result

        except Exception as e:
            print(f"Ошибка анализа динамики заказов: {e}")
            return pd.DataFrame()

    def create_clients_network(self) -> nx.Graph:
        """Построение графа связей клиентов по географии"""
        try:
            clients = self.db.clients.get_all()
            orders = self.db.orders.get_all()

            G = nx.Graph()

            # Добавляем узлы (клиентов)
            for client in clients:
                city = self._extract_city(client.address)
                G.add_node(client.id,
                           name=client.name,
                           city=city,
                           orders=0)

            # Считаем заказы для каждого клиента
            for order in orders:
                if order.client_id in G.nodes:
                    G.nodes[order.client_id]['orders'] += 1

            # Добавляем связи по городу
            cities = {}
            for node in G.nodes(data=True):
                city = node[1]['city']
                if city and city != 'Неизвестно':
                    if city not in cities:
                        cities[city] = []
                    cities[city].append(node[0])

            # Создаем связи между клиентами из одного города
            for city, client_ids in cities.items():
                if len(client_ids) > 1:
                    for i in range(len(client_ids)):
                        for j in range(i + 1, len(client_ids)):
                            G.add_edge(client_ids[i], client_ids[j], weight=1, type='city')

            return G

        except Exception as e:
            print(f"Ошибка построения графа: {e}")
            return nx.Graph()

    def get_sales_by_category(self) -> pd.DataFrame:
        """Продажи по категориям товаров"""
        try:
            orders = self.db.orders.get_all()
            products = self.db.products.get_all()

            # Создаем словарь товаров
            product_dict = {p.id: p for p in products}

            # Собираем данные о продажах
            sales_data = []
            for order in orders:
                for item in order.items:
                    product = product_dict.get(item.product_id)
                    if product:
                        sales_data.append({
                            'category': product.category if product.category else 'Без категории',
                            'revenue': item.price * item.quantity,
                            'quantity': item.quantity
                        })

            df = pd.DataFrame(sales_data)

            if not df.empty:
                result = df.groupby('category').agg(
                    total_revenue=('revenue', 'sum'),
                    total_quantity=('quantity', 'sum')
                ).reset_index()
                return result.sort_values('total_revenue', ascending=False)

            return pd.DataFrame()

        except Exception as e:
            print(f"Ошибка анализа продаж по категориям: {e}")
            return pd.DataFrame()

    def _extract_city(self, address: str) -> str:
        """Извлечение города из адреса"""
        if not address:
            return 'Неизвестно'

        # Простая эвристика для извлечения города
        parts = address.split(',')
        if len(parts) >= 2:
            # Пытаемся найти город в начале адреса
            for part in parts:
                part = part.strip()
                if any(keyword in part.lower() for keyword in
                       ['москва', 'санкт-петербург', 'спб', 'екатеринбург',
                        'новосибирск', 'казань', 'нижний', 'ростов', 'краснодар']):
                    return part

                if any(part.lower().endswith(suffix) for suffix in
                       ['град', 'город', 'г.', 'г ']):
                    return part

        return 'Неизвестно'

    def create_revenue_chart(self, figsize: Tuple[int, int] = (10, 6)):
        """Создание графика выручки"""
        dynamics = self.get_orders_dynamics(30)

        if dynamics.empty:
            return None

        fig, ax = plt.subplots(figsize=figsize)
        ax.plot(dynamics['date'], dynamics['daily_revenue'],
                marker='o', linewidth=2, markersize=4)
        ax.set_title('Динамика выручки по дням', fontsize=14, fontweight='bold')
        ax.set_xlabel('Дата')
        ax.set_ylabel('Выручка, руб.')
        ax.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        plt.tight_layout()

        return fig

    def create_orders_chart(self, figsize: Tuple[int, int] = (10, 6)):
        """Создание графика количества заказов"""
        dynamics = self.get_orders_dynamics(30)

        if dynamics.empty:
            return None

        fig, ax = plt.subplots(figsize=figsize)
        ax.bar(dynamics['date'], dynamics['order_count'], alpha=0.7)
        ax.set_title('Количество заказов по дням', fontsize=14, fontweight='bold')
        ax.set_xlabel('Дата')
        ax.set_ylabel('Количество заказов')
        ax.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        plt.tight_layout()

        return fig

    def create_top_clients_chart(self, figsize: Tuple[int, int] = (10, 6)):
        """Создание графика топ клиентов"""
        top_clients = self.get_top_clients_by_orders(10)

        if top_clients.empty:
            return None

        fig, ax = plt.subplots(figsize=figsize)
        colors = plt.cm.Set3(np.linspace(0, 1, len(top_clients)))

        bars = ax.barh(range(len(top_clients)), top_clients['order_count'], color=colors)
        ax.set_yticks(range(len(top_clients)))
        ax.set_yticklabels(top_clients['name'])
        ax.set_xlabel('Количество заказов')
        ax.set_title('Топ клиентов по количеству заказов', fontsize=14, fontweight='bold')
        ax.invert_yaxis()

        # Добавляем значения на столбцы
        for i, bar in enumerate(bars):
            width = bar.get_width()
            ax.text(width + 0.1, bar.get_y() + bar.get_height() / 2,
                    f'{int(width)}', ha='left', va='center')

        plt.tight_layout()
        return fig

    def create_network_graph(self, figsize: Tuple[int, int] = (12, 8)):
        """Создание графа связей"""
        G = self.create_clients_network()

        if len(G.nodes) == 0:
            return None

        fig, ax = plt.subplots(figsize=figsize)

        # Позиционирование узлов
        pos = nx.spring_layout(G, k=1, iterations=50)

        # Размер узлов зависит от количества заказов
        node_sizes = [500 + G.nodes[node]['orders'] * 100 for node in G.nodes]

        # Цвет узлов зависит от города
        cities = list(set([G.nodes[node]['city'] for node in G.nodes]))
        city_colors = {city: plt.cm.tab10(i / len(cities)) for i, city in enumerate(cities)}
        node_colors = [city_colors[G.nodes[node]['city']] for node in G.nodes]

        # Рисуем граф
        nx.draw_networkx_nodes(G, pos, node_size=node_sizes,
                               node_color=node_colors, alpha=0.8, ax=ax)
        nx.draw_networkx_edges(G, pos, alpha=0.3, ax=ax)

        # Подписи узлов
        labels = {node: G.nodes[node]['name'] for node in G.nodes}
        nx.draw_networkx_labels(G, pos, labels, font_size=8, ax=ax)

        ax.set_title('Граф связей клиентов по городам', fontsize=14, fontweight='bold')
        ax.axis('off')

        # Легенда
        legend_elements = []
        for city, color in city_colors.items():
            legend_elements.append(plt.Line2D([0], [0], marker='o', color='w',
                                              markerfacecolor=color, markersize=10, label=city))

        ax.legend(handles=legend_elements, loc='upper left', bbox_to_anchor=(1, 1))

        plt.tight_layout()
        return fig