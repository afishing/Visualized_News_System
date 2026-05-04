import os

from PyQt5.QtWidgets import QMessageBox
from PyQt5.QtWidgets import QMainWindow
from login import Ui_Form
import pymysql

def select_user(username, password):
    cursor = get_cursor()
    cursor.execute(
        "SELECT * FROM users WHERE username=%s AND password=%s", (username, password)
    )
    return cursor.fetchall()

def insert_user(username, password):
    cursor = get_cursor()
    cursor.execute(
        "INSERT INTO users (username, password,type_id) VALUES (%s, %s ,%s)", (username, password, 2)
    )
    cursor.connection.commit()


def get_cursor():
    conn = pymysql.connect(
        host="localhost", user="root", password="wsp0222.", database="news_db"
    )
    cursor = conn.cursor()
    return cursor










class MainWindow(QMainWindow,Ui_Form):
    def __init__(self, parent=None):
        super(MainWindow, self).__init__()
        self.setupUi(self)
        self.pushButton.clicked.connect(self.login)
        self.pushButton_2.clicked.connect(self.register)
    def login(self):
        cursor = get_cursor()
        username = self.lineEdit.text()
        password = self.lineEdit_2.text()
        result = select_user(username, password)
        if result:
            os.system(r'python E:\Desktop\飞鱼.c\python\深度学习\com.afishing\db_expertime\user_sys\Sys_MainWindow.py')
        else:
            QMessageBox.information(self, "登录失败", "登录失败")


    def register(self):
        username = self.lineEdit.text()
        password = self.lineEdit_2.text()
        insert_user(username, password)
        os.system(r'python E:\Desktop\飞鱼.c\python\深度学习\com.afishing\db_expertime\user_sys\Sys_MainWindow.py')



if __name__ == '__main__':
    import sys
    from PyQt5.QtWidgets import QApplication
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())