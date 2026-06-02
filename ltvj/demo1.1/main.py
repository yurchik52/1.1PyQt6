import os
import sys
from db import auth
from app import AppWindow
from PyQt6.QtWidgets import *
from PyQt6.QtCore import Qt

class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        self.setWindowTitle("Авторизация")
        self.resize(350, 200)
        self.lbl = QLabel("<center>Авторизация</center>")
        self.lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.login_line = QLineEdit()
        self.login_line.setPlaceholderText("Логин")
        self.pass_line = QLineEdit()
        self.pass_line.setPlaceholderText("Пароль")

        self.btn_login = QPushButton("Войти")
        self.btn_guest = QPushButton("Гость")

        for w in (self.lbl, self.login_line, self.pass_line, self.btn_login, self.btn_guest):
            layout.addWidget(w)

        self.btn_login.clicked.connect(self.try_login)
        self.btn_guest.clicked.connect(lambda: self.main_win({'username': 'guest', 'role_name': 'client'}))

    def try_login(self):
        try:
            user = auth(self.login_line.text(), self.pass_line.text())
            if user:
                QMessageBox.information(self, 'Успешно', 'Welcome')
                self.main_win(user)
        except Exception as e:
            QMessageBox.warning(self, 'Ошибка', 'Упс, что-то не так')
            print(e)

    def main_win(self, user):
        self.win = AppWindow(user)
        self.win.show()
        self.close()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = LoginWindow()
    window.show()
    sys.exit(app.exec())