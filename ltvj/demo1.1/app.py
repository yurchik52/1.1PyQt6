import os
import sys
from product import *
from db import run_query
from PyQt6.QtWidgets import *
from PyQt6.QtCore import Qt

class AppWindow(QMainWindow):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.role = self.user['role_name']
        self.sort_asc = True

        self.setWindowTitle("Обувной магазин")
        self.resize(800, 500)

        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)
        self.menu_tab = QWidget()
        self.tabs.addTab(self.menu_tab, 'Меню')
        self.setup_menu()

    def logout(self):
        os.execl(sys.executable, sys.executable, *sys.argv)

    def add_btn(self, text, func, layout):
        btn = QPushButton(text)
        btn.clicked.connect(func)
        btn.setStyleSheet("background-color: #7FFF00; font-family: Times New Roman;")
        layout.addWidget(btn)
        return btn
    
    def setup_menu(self):
        layout = QVBoxLayout(self.menu_tab)
        admin_layout = QHBoxLayout()

        exit_btn = self.menuBar().addAction('Выйти')
        exit_btn.triggered.connect(self.logout)

        if self.role == 'admin':
            self.add_btn('Добавить', lambda: ProductManager.add_product(self), admin_layout)
            self.add_btn('Удалить', lambda: ProductManager.delete_product(self), admin_layout)
            self.add_btn('Изменить', lambda: ProductManager.change_product(self), admin_layout)
        if self.role in ['admin', 'manager']:
            self.add_btn('Управление заказами', self.manage_orders, admin_layout)

        layout.addLayout(admin_layout)

        if self.role in ['admin', 'manager']:
            filt = QHBoxLayout()

            self.search = QLineEdit()
            self.search.setPlaceholderText("Поиск...")
            self.search.textChanged.connect(self.load_product)

            self.supplier_cb = QComboBox()
            self.supplier_cb.addItem('Все поставщики', None)

            for s in run_query("SELECT name, supplier_id FROM Suppliers", fetch='all'):
                self.supplier_cb.addItem(s['name'], s['supplier_id'])

            self.supplier_cb.currentIndexChanged.connect(self.load_product)

            self.sort_btn = QPushButton("Склад: По возростанию")
            self.sort_btn.clicked.connect(self.toggle_sort)

            filt.addWidget(QLabel('Поиск:'))
            filt.addWidget(self.search)
            filt.addWidget(QLabel('Поставищики:'))
            filt.addWidget(self.supplier_cb)
            filt.addWidget(self.sort_btn)
            layout.addLayout(filt)

        scroll = QScrollArea(widgetResizable=True)
        self.grid_w = QWidget()
        self.grid = QGridLayout(self.grid_w)
        scroll.setWidget(self.grid_w)
        layout.addWidget(scroll)
        self.load_product()

    def toggle_sort(self):
        self.sort_asc = not self.sort_asc
        if self.sort_asc:
            self.sort_btn.setText("Склад: По возрастанию")
        else:
            self.sort_btn.setText("Склад: По убыванию")
        self.load_product()

    def load_product(self):
        for i in reversed(range(self.grid.count())):
            self.grid.itemAt(i).widget().setParent(None)

        search = ''
        sup_id = None
        product = run_query(PRODUCT_SQL, fetch='all') or []

        if hasattr(self, 'search'):
            search = self.search.text().strip().lower()

        if hasattr(self, 'supplier_cb'):
            sup_id = self.supplier_cb.currentData()

        filtered = []
        for p in product:
            if sup_id and p.get('supplier_id') != sup_id:
                continue
            if search:
                text = ' '.join(str(p.get(k) or ' ') for k in (
                    'name', 'category', 'manufacture', 'supplier', 'unit'
                )).lower()

                if search not in text:
                    continue
            filtered.append(p)

        filtered.sort(
            key=lambda x: int(x.get('quantity') or 0),
            reverse=not self.sort_asc if hasattr(self, 'sort_asc') else False
        )

        for i, p in enumerate(filtered):
            card = QFrame()
            card.setFixedHeight(110)
            card.setStyleSheet(card_style(p['quantity'], p['discount']))
            h = QHBoxLayout(card)

            img = QLabel()
            img.setFixedSize(80, 80)
            img.setPixmap(get_product_pixmap(p.get('image_path')))

            info = QLabel(
                f"<span style = 'front-size: 12px; font-family: Times New Roman;'><b>{p['name']}</b></span><br>"
                f"Категория: {p.get('category') or '-'} | Бренд: {p.get('manufacture') or '-'}<br>"
                f"Наличие: <b>{p['quantity']} {p['unit']}</b> | Скидка: {float(p.get('discount') or 0):.0f}%<br>"
                f"Цена: {price_html(p['price'], p['discount'])}"
            )
            info.setFixedHeight(100)

            h.addWidget(img)
            h.addWidget(info)
            self.grid.addWidget(card, i, 0)

    def manage_orders(self):
        # Создаем вкладку и таблицу
        orders_tab = QWidget()
        layout = QVBoxLayout(orders_tab)
        table = QTableWidget()
        layout.addWidget(table)

        # Всего один простой запрос к базе данных
        query = """
            SELECT o.order_id, u.username, s.name, o.address, o.order_date 
            FROM Orders o 
            LEFT JOIN Users u ON o.user_id = u.user_id
            LEFT JOIN Status s ON o.status_id = s.status_id
        """
        orders = run_query(query, fetch='all') or []

        # Настраиваем колонки
        headers = ["ID", "Клиент", "Статус", "Адрес", "Дата"]
        table.setColumnCount(len(headers))
        table.setHorizontalHeaderLabels(headers)
        table.setRowCount(len(orders))

        # Заполняем ячейки данными
        for r, order in enumerate(orders):
            row_data = list(order.values()) if isinstance(order, dict) else order
            for c, val in enumerate(row_data):
                table.setItem(r, c, QTableWidgetItem(str(val if val is not None else '-')))

        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        # Отображаем вкладку
        self.tabs.addTab(orders_tab, 'Заказы')
        self.tabs.setCurrentWidget(orders_tab)