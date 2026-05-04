import os

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QMessageBox, QVBoxLayout, QPushButton, QTableWidgetItem
from PyQt5.QtWidgets import QMainWindow
from sys_menu import Ui_Form
import pymysql
from source_all import insert_source, get_sources, delete_source, update_source, get_sources

def select_user(username, password):
    cursor = get_cursor()
    cursor.execute(
        "SELECT * FROM users WHERE username=%s AND password=%s", (username, password)
    )
    return cursor.fetchall()

def insert_user(username, password):
    cursor = get_cursor()
    cursor.execute(
        "INSERT INTO users (username, password,type_id) VALUES (%s, %s, %s)", (username, password, 2)
    )
    cursor.connection.commit()



def get_users():
    """获取新闻数据"""
    cursor = get_cursor()
    cursor.execute("SELECT * FROM users")
    # 返回数组，元素是每个新闻的列表
    arr = cursor.fetchall()
    data = []
    for item in arr:
        data.append({
            'uid': item[0],
            'username': item[1],
            'password': item[2],
            'type_id': item[3],
        })
    return data


def get_cursor():
    conn = pymysql.connect(
        host="localhost", user="root", password="wsp0222.", database="news_db"
    )
    cursor = conn.cursor()
    return cursor

def delete_user(uid):
    cursor = get_cursor()
    cursor.execute("DELETE FROM users WHERE uid=%s", uid)
    cursor.connection.commit()

def update_user(data):
    cursor = get_cursor()
    cursor.execute(
        "UPDATE users SET username=%s, password=%s, type_id=%s WHERE uid=%s",
        (data["username"], data["password"], data["type_id"], data["uid"])
    )
    cursor.connection.commit()

def select_by_id(uid):
    cursor = get_cursor()
    cursor.execute("SELECT * FROM users WHERE uid=%s", uid)
    arr = cursor.fetchall()
    data = []
    for item in arr:
        data.append({
            'uid': item[0],
            'username': item[1],
            'password': item[2],
            'type_id': item[3],
        })
    return data










class MainWindow(QMainWindow,Ui_Form):
    def __init__(self, parent=None):
        super(MainWindow, self).__init__()
        self.setupUi(self)
        self.show_data_news()

        self.pushButton_2.clicked.connect(self.handle_update_clicked)


        self.pushButton.clicked.connect(self.ins_user)

        self.pushButton_3.clicked.connect(self.to_category)
        self.pushButton_4.clicked.connect(self.to_source)
        self.pushButton_5.clicked.connect(self.to_main)

        self.pushButton_6.clicked.connect(self.select_by_id)


    def select_by_id(self):
        uid = self.lineEdit_3.text()
        data = select_by_id(uid)
        print(data)
        # 将数据回显在QMessageBox
        if not data:
            QMessageBox.information(self, "错误", "未找到用户！")
            return
        QMessageBox.information(self, "分类信息",
                                f"用户ID：{data[0]['uid']}\n 用户名：{data[0]['username']}\n密码：{data[0]['password']}\n权限：{data[0]['type_id']}")
        self.lineEdit_3.clear()


    def ins_user(self):
        username = self.lineEdit.text()
        password = self.lineEdit_2.text()
        insert_user(username,password)
        self.show_data_news()


    def to_category(self):
        os.system(r'python E:\Desktop\飞鱼.c\python\深度学习\com.afishing\db_expertime\category_sys\Sys_MainWindow.py')

    def to_source(self):
        os.system(r'python E:\Desktop\飞鱼.c\python\深度学习\com.afishing\db_expertime\source_sys\Sys_MainWindow.py')

    def to_main(self):
        os.system(r'python E:\Desktop\飞鱼.c\python\深度学习\com.afishing\db_expertime\Main.py')



    ############################################
    # 用户模块


    def show_data_news(self):
        data_news = get_users()
        print(data_news)

        layout = QVBoxLayout()
        layout.addWidget(self.tableWidget_users)
        self.setLayout(layout)

        self.load_data(data_news)

    def load_data(self, data):
        self.tableWidget_users.clear()
        if not data:
            return

        # 添加“操作”列到表头
        headers = ["操作"] + ["uid", "username", "password", "type_id"]

        # 设置表格维度
        self.tableWidget_users.setRowCount(len(data))
        self.tableWidget_users.setColumnCount(len(headers))
        self.tableWidget_users.setHorizontalHeaderLabels(headers)

        # 填充数据
        for row_idx, row_data in enumerate(data):
            # 在首列添加删除按钮
            delete_btn = QPushButton("删除")
            delete_btn.clicked.connect(self.handle_delete_clicked)  # 连接点击信号
            self.tableWidget_users.setCellWidget(row_idx, 0, delete_btn)

            # 填充其他列的数据
            for col_idx in range(1, len(headers)):
                key = headers[col_idx]
                value = str(row_data.get(key, ""))
                item = QTableWidgetItem(value)
                item.setTextAlignment(Qt.AlignCenter)
                self.tableWidget_users.setItem(row_idx, col_idx, item)

        # 自适应列宽
        self.tableWidget_users.resizeColumnsToContents()

    def handle_delete_clicked(self):
        # 获取被点击的按钮
        button = self.sender()
        if button:
            # 找到按钮所在的行
            pos = button.pos()
            index = self.tableWidget_users.indexAt(pos)
            if index.isValid():
                row = index.row()

                # 查找“nid”所在的列索引
                nid_col = -1
                for col in range(self.tableWidget_users.columnCount()):
                    header = self.tableWidget_users.horizontalHeaderItem(col)
                    if header and header.text() == "uid":
                        nid_col = col
                        break
                if nid_col == -1:
                    print("错误：未找到uid列")
                    return

                # 获取nid值并从数据库删除
                nid_item = self.tableWidget_users.item(row, nid_col)
                if nid_item:
                    nid = nid_item.text()
                    delete_user(nid)  # 确保Database类有delete_news方法

                # 从表格中移除行
                self.tableWidget_users.removeRow(row)

    def handle_update_clicked(self):

        # 获取列索引
        headers = [self.tableWidget_users.horizontalHeaderItem(col).text() for col in
                   range(self.tableWidget_users.columnCount())]
        nid_col = headers.index("uid")

        # 遍历所有行
        for row in range(self.tableWidget_users.rowCount()):
            # 获取各列数据
            data_n = {}
            data_n['uid'] = self.tableWidget_users.item(row, 1).text()
            data_n['username'] = self.tableWidget_users.item(row, 2).text()
            data_n['password'] = self.tableWidget_users.item(row, 3).text()
            data_n['type_id'] = self.tableWidget_users.item(row, 4).text()


            # print(data_n)

            # 执行更新
            update_user(data_n)

        QMessageBox.information(self, "成功", "数据更新完成！")















if __name__ == '__main__':
    import sys
    from PyQt5.QtWidgets import QApplication
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())