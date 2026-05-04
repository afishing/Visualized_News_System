import os
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QMessageBox, QVBoxLayout, QPushButton, QTableWidgetItem
from PyQt5.QtWidgets import QMainWindow
from sys_menu import Ui_Form
import pymysql

# 获取新闻分类数据
def get_categories():
    """获取分类数据"""
    cursor = get_cursor()
    cursor.execute("SELECT * FROM new_category")
    # 返回数组，元素是每个分类的列表
    arr = cursor.fetchall()
    data = []
    for item in arr:
        data.append({
            'cid': item[0],
            'new_cname': item[1],
            'addtime': item[2],
        })
    return data

# 插入分类数据
def insert_category(cid, cname, addtime):
    cursor = get_cursor()
    cursor.execute(
        "INSERT INTO new_category (cid, new_cname, addtime) VALUES (%s, %s, %s)", (cid, cname, addtime)
    )
    cursor.connection.commit()

# 更新分类数据
def update_category(data):
    cursor = get_cursor()
    cursor.execute(
        "UPDATE new_category SET new_cname=%s, addtime=%s WHERE cid=%s",
        (data["new_cname"], data["addtime"], data["cid"])
    )
    cursor.connection.commit()

# 删除分类数据
def delete_category(cid):
    cursor = get_cursor()
    cursor.execute("DELETE FROM new_category WHERE cid= '%s'" % cid)
    cursor.connection.commit()

# 获取数据库游标
def get_cursor():
    conn = pymysql.connect(
        host="localhost", user="root", password="wsp0222.", database="news_db"
    )
    cursor = conn.cursor()
    return cursor

def select_by_id(cid):
    cursor = get_cursor()
    cursor.execute("SELECT * FROM new_category WHERE cid= '%s'" % cid)
    arr = cursor.fetchall()
    data = []
    for item in arr:
        data.append({
            'cid': item[0],
            'new_cname': item[1],
            'addtime': item[2],
        })
    return data

class MainWindow(QMainWindow, Ui_Form):
    def __init__(self, parent=None):
        super(MainWindow, self).__init__()
        self.setupUi(self)
        self.show_data_categories()
        self.pushButton.clicked.connect(self.ins_category)
        self.pushButton_2.clicked.connect(self.handle_update_clicked)
        self.pushButton_3.clicked.connect(self.select_by_cid)


    def select_by_cid(self):
        cid = self.lineEdit_4.text()
        data = select_by_id(cid)
        print(data)
        if not data:
            QMessageBox.information(self, "错误", "未找到分类！")
            return
        # 弹出一个对话框，显示分类信息
        QMessageBox.information(self, "分类信息", f"分类ID：{data[0]['cid']}\n分类名称：{data[0]['new_cname']}\n添加时间：{data[0]['addtime']}")
        self.lineEdit_4.clear()


    # 插入分类数据
    def ins_category(self):
        cid = self.lineEdit_3.text()
        new_cname = self.lineEdit.text()
        addtime = self.lineEdit_2.text()
        insert_category(cid, new_cname, addtime)
        self.show_data_categories()

    # 显示分类数据
    def show_data_categories(self):
        data_categories = get_categories()
        print(data_categories)

        layout = QVBoxLayout()
        layout.addWidget(self.tableWidget_users)
        self.setLayout(layout)

        self.load_data(data_categories)

    # 加载数据到表格
    def load_data(self, data):
        self.tableWidget_users.clear()
        if not data:
            return

        # 添加“操作”列到表头
        headers = ["操作"] + ["cid", "new_cname", "addtime"]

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

    # 处理删除按钮点击事件
    def handle_delete_clicked(self):
        # 获取被点击的按钮
        button = self.sender()
        if button:
            # 找到按钮所在的行
            pos = button.pos()
            index = self.tableWidget_users.indexAt(pos)
            if index.isValid():
                row = index.row()

                # 查找“cid”所在的列索引
                cid_col = -1
                for col in range(self.tableWidget_users.columnCount()):
                    header = self.tableWidget_users.horizontalHeaderItem(col)
                    if header and header.text() == "cid":
                        cid_col = col
                        break
                if cid_col == -1:
                    print("错误：未找到cid列")
                    return

                # 获取cid值并从数据库删除
                cid_item = self.tableWidget_users.item(row, cid_col)
                if cid_item:
                    cid = cid_item.text()
                    delete_category(cid)  # 调用删除分类函数

                # 从表格中移除行
                self.tableWidget_users.removeRow(row)

    # 处理更新按钮点击事件
    def handle_update_clicked(self):
        # 获取列索引
        headers = [self.tableWidget_users.horizontalHeaderItem(col).text() for col in
                   range(self.tableWidget_users.columnCount())]
        cid_col = headers.index("cid")

        # 遍历所有行
        for row in range(self.tableWidget_users.rowCount()):
            # 获取各列数据
            data_c = {}
            data_c['cid'] = self.tableWidget_users.item(row, cid_col).text()
            data_c['new_cname'] = self.tableWidget_users.item(row, 2).text()
            data_c['addtime'] = self.tableWidget_users.item(row, 3).text()

            # 执行更新
            update_category(data_c)

        QMessageBox.information(self, "成功", "数据更新完成！")

if __name__ == '__main__':
    import sys
    from PyQt5.QtWidgets import QApplication
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())