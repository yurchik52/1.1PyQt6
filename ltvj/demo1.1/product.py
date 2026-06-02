import os
import sys
from db import run_query
from PyQt6.QtWidgets import *
from PyQt6.QtGui import *
from PyQt6.QtCore import Qt

PRODUCT_SQL = """
    SELECT 
        p.*,
        c.name AS category,
        m.name AS manufacture,
        s.name AS supplier
    FROM Products p
    LEFT JOIN Categories c ON p.category_id = c.category_id
    LEFT JOIN Manufacturers m ON p.manufacture_id = m.manufacture_id
    LEFT JOIN Suppliers s ON p.supplier_id = s.supplier_id
"""

def price_html(price, discount):
    price, discount = float(price), float(discount)
    if discount > 0:
        final = round(price * (1 - discount / 100), 2)
        return (
            f"<span style = 'color: red; text-decoration: line-through;'>{price:.0f} P.</span>"
            f"<span style = 'color: black; font-weight: bold;'>{final:.0f} P.</span>"
        )
    return f"<b>{price:.0f} P.</b>"
    
def get_product_pixmap(path):
    pix = QPixmap(80, 80)
    if path and os.path.exists(path):
        pix.load(path)
        return pix.scaled(80, 80, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
    
    pix.fill(QColor('#FFFFFF'))
    return pix

def card_style(stock, discount):
    discount = float(discount or 0)
    stock = int(stock or 0)
    st = "border-radius: 5px; border: 1px solid #ddd; padding: 6px;"
    if stock <= 0:
        st += "background-color: #00FA9A"
    elif discount > 15:
        st += "background-color: #2E8B57"
    else:
        st += "background-color: #FFFFFF"
    return st

class ProductManager:
    @staticmethod
    def add_product(parent_window):
        name, ok1 = QInputDialog.getText(parent_window, "Добавить", "Название обуви:")
        price, ok2 = QInputDialog.getDouble(parent_window, "Добавить", "Цена (Р):", 5000, 0, 999999, 2)
        stock, ok3 = QInputDialog.getInt(parent_window, "Добавить", "Остаток на складе:", 10, 0, 99999)
        
        if ok1 and ok2 and ok3 and name.strip():
            run_query(
                "INSERT INTO Products (name, category_id, manufacture_id, supplier_id, price, unit, quantity, discount) "
                "VALUES (%s, 1, 1, 1, %s, 'шт', %s, 0)", (name, price, stock)
            )
            parent_window.load_product()

    @staticmethod
    def delete_product(parent_window):
        name, ok = QInputDialog.getText(parent_window, "Удалить товар", "Введите точное название для удаления:")
        if not ok or not name.strip(): return

        try:
            run_query("DELETE FROM Products WHERE name = %s", (name,))
            parent_window.load_product()
        except Exception:
            QMessageBox.warning(parent_window, "Ошибка", "Не удалось удалить. Возможно, товар есть в заказах.")

    @staticmethod
    def change_product(parent_window):
        name, ok = QInputDialog.getText(parent_window, "Изменить товар", "Введите точное название товара:")
        prod = run_query("SELECT product_id, price, quantity FROM Products WHERE name=%s", (name,), fetch='one') if ok else None
        if not prod: return

        price, ok_p = QInputDialog.getDouble(parent_window, "Изменение", "Новая цена:", float(prod['price']), 0, 999999, 2)
        qty, ok_q = QInputDialog.getInt(parent_window, "Изменение", "Новый остаток:", int(prod['quantity']), 0, 99999)

        if ok_p and ok_q:
            run_query("UPDATE Products SET price=%s, quantity=%s WHERE product_id=%s", (price, qty, prod['product_id']))
            parent_window.load_product()