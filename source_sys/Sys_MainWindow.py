import os

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QMessageBox, QVBoxLayout, QPushButton, QTableWidgetItem
from PyQt5.QtWidgets import QMainWindow
from sys_menu import Ui_Form
import pymysql


import pymysql






# 给new_source表写出上述的增删改查方法


def get_sources():
    """获取新闻数据"""
    cursor = get_cursor()
    cursor.execute("SELECT * FROM new_source")
    # 返回数组，元素是每个新闻的列表
    arr = cursor.fetchall()
    data = []
    for item in arr:
        data.append({
            'sid': item[0],
            'sname': item[1],
            'addtime': item[2],
        })
    return data

def insert_source(sid, sname, addtime):
    cursor = get_cursor()
    cursor.execute(
        "INSERT INTO new_source (sid,sname, addtime) VALUES (%s,%s, %s)", (sid, sname, addtime)
    )
    cursor.connection.commit()




def update_source(data):
    cursor = get_cursor()
    cursor.execute(
        "UPDATE new_source SET sid=%s, sname=%s,addtime=%s WHERE sid=%s",
        (data["sid"], data["sname"], data["addtime"], data["sid"])
    )
    cursor.connection.commit()

def get_cursor():
    conn = pymysql.connect(
        host="localhost", user="root", password="wsp0222.", database="news_db"
    )
    cursor = conn.cursor()
    return cursor

def delete_source(sid):
    cursor = get_cursor()
    cursor.execute("DELETE FROM new_source WHERE sid= '%s'" % sid)
    cursor.connection.commit()

def select_by_id(sid):
    cursor = get_cursor()
    cursor.execute("SELECT * FROM new_source WHERE sid= '%s'" % sid)
    arr = cursor.fetchall()
    data = []
    for item in arr:
        data.append({
            'sid': item[0],
            'sname': item[1],
            'addtime': item[2],
        })

    return data














class MainWindow(QMainWindow,Ui_Form):
    def __init__(self, parent=None):
        super(MainWindow, self).__init__()
        self.setupUi(self)
        self.show_data_news()
        self.pushButton.clicked.connect(self.ins_source)
        self.pushButton_2.clicked.connect(self.handle_update_clicked)
        self.pushButton_2.clicked.connect(self.handle_delete_clicked)
        self.pushButton_3.clicked.connect(self.select_by_id)

    def select_by_id(self):
        sid = self.lineEdit_4.text()
        data = select_by_id(sid)
        print(data)
        # 将数据回显到QMessageBox
        if not data:
            QMessageBox.information(self, "错误", "未找到来源！")
            return
        QMessageBox.information(self, "分类信息",
                                f"分类ID：{data[0]['sid']}\n分类名称：{data[0]['sname']}\n添加时间：{data[0]['addtime']}")
        self.lineEdit_4.clear()



    def ins_source(self):
        sid = self.lineEdit_3.text()
        sname = self.lineEdit.text()
        addtime = self.lineEdit_2.text()
        insert_source(sid, sname, addtime)
        self.show_data_news()







    ###############################################
    # 来源模块


    def show_data_news(self):
        data_news = get_sources()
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
        headers = ["操作"] + ["sid", "sname", "addtime"]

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
                    if header and header.text() == "sid":
                        nid_col = col
                        break
                if nid_col == -1:
                    print("错误：未找到sid列")
                    return

                # 获取nid值并从数据库删除
                nid_item = self.tableWidget_users.item(row, nid_col)
                if nid_item:
                    nid = nid_item.text()
                    delete_source(nid)  # 确保Database类有delete_news方法

                # 从表格中移除行
                self.tableWidget_users.removeRow(row)

    def handle_update_clicked(self):

        # 获取列索引
        headers = [self.tableWidget_users.horizontalHeaderItem(col).text() for col in
                   range(self.tableWidget_users.columnCount())]
        nid_col = headers.index("sid")

        # 遍历所有行
        for row in range(self.tableWidget_users.rowCount()):
            # 获取各列数据
            data_n = {}
            data_n['sid'] = self.tableWidget_users.item(row, 1).text()
            data_n['sname'] = self.tableWidget_users.item(row, 2).text()
            data_n['addtime'] = self.tableWidget_users.item(row, 3).text()


            # print(data_n)

            # 执行更新
            update_source(data_n)

        QMessageBox.information(self, "成功", "数据更新完成！")











if __name__ == '__main__':
    import sys
    from PyQt5.QtWidgets import QApplication
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())