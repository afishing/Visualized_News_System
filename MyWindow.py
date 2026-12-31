from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap
from PyQt5.QtWidgets import QMainWindow, QTableWidgetItem, QVBoxLayout, QTableView, QDialog, QTableWidget, QLabel, \
    QPushButton, QMessageBox
from matplotlib import pyplot as plt
from wordcloud import WordCloud
from database import Database

from system import Ui_Form


class MyWindow(QMainWindow, Ui_Form):
    def __init__(self):
        super(MyWindow, self).__init__()
        self.setupUi(self)
        self.init_ui()

    def init_ui(self):
        # # 绑定按钮点击事件
        # self.button_new.clicked.connect(lambda: self.generate_wordcloud_and_piechart("news"))
        # self.button_money.clicked.connect(lambda: self.generate_wordcloud_and_piechart("money"))
        # self.button_tech.clicked.connect(lambda: self.generate_wordcloud_and_piechart("tech"))
        # self.button_culture.clicked.connect(lambda: self.generate_wordcloud_and_piechart("culture"))




        # 给init_btn绑定点击事件
        self.search_button = QPushButton("组合检索 (Ctrl+F)", self)
        self.search_button.setGeometry(20, 586, 155, 27)
        self.search_button.setShortcut("Ctrl+F")
        self.search_button.clicked.connect(self.open_news_search)
        self.init_btn.clicked.connect(self.generate_wordcloud_and_piechart)
        self.init_btn_2.clicked.connect(self.show_data_news)
        self.show_btn.clicked.connect(self.show_juhe_table)

        self.button_new_2.clicked.connect(self.cralwer_wy)
        self.button_new_3.clicked.connect(self.cralwer_xl)

        self.pushButton.clicked.connect(self.handle_update_clicked)

        self.btn_find.clicked.connect(self.find_news)

        self.btn_insert.clicked.connect(self.insert_news)

        self.pushButton_2.clicked.connect(self.find_like_title_news)

        self.pushButton_3.clicked.connect(self.find_most_news)

    def open_news_search(self):
        from news_search import NewsSearchDialog

        db = Database()
        try:
            articles = db.get_news()
        finally:
            db.close()
        dialog = NewsSearchDialog(articles, self)
        try:
            dialog.exec_()
        finally:
            dialog.deleteLater()

    def find_most_news(self):
        data = Database().find_most_news()
        data_show = {}
        data_show['nid'] = data[0]
        data_show['title'] = data[3]
        data_show['time'] = data[4]
        data_show['source'] = data[8]
        data_show['tienum'] = data[10]
        print(data_show)
        # 创建一个对话框，显示新闻信息
        dialog = QDialog()
        dialog.setWindowTitle('新闻信息')
        layout = QVBoxLayout()
        for key, value in data_show.items():
            label = QLabel(f'{key}: {value}')
            layout.addWidget(label)
        dialog.setLayout(layout)
        dialog.exec_()
        print('done')

    def find_like_title_news(self):
        like_title = self.lineEdit_5.text()
        print(like_title)
        data = Database().find_like_title_news(like_title)
        data_show = {}
        data_show['nid'] = data[0]
        data_show['title'] = data[3]
        data_show['time'] = data[4]
        data_show['source'] = data[8]
        data_show['tienum'] = data[10]
        data_show['from'] = data[13]
        data_show['category'] = data[16]
        print(data_show['from'])

        # 创建一个对话框，显示新闻信息
        dialog = QDialog()
        dialog.setWindowTitle('新闻信息')
        layout = QVBoxLayout()
        for key, value in data_show.items():
            label = QLabel(f'{key}: {value}')
            layout.addWidget(label)
        dialog.setLayout(layout)
        dialog.exec_()


    def insert_news(self):
        # 获取输入框的内容
        data_ins = {}
        data_ins['title'] = self.lineEdit_2.text()
        data_ins['content'] = self.text_content.toPlainText()
        data_ins['source'] = self.lineEdit_4.text()
        data_ins['time'] = self.lineEdit_3.text()

        # 插入数据
        Database().insert_single_news(data_ins)
        # 刷新表格
        self.show_data_news()
        # 提示插入成功
        QMessageBox.information(self, "成功", "数据插入成功！")


    def find_news(self):
        line = self.lineEdit.text()
        data = Database().find_new(line)
        data_show = {}
        data_show['nid'] = data[0]
        data_show['title'] = data[3]
        data_show['time'] = data[4]
        data_show['source'] = data[8]
        data_show['tienum'] = data[10]
        print(data_show)
        # 创建一个对话框，显示新闻信息
        dialog = QDialog()
        dialog.setWindowTitle('新闻信息')
        layout = QVBoxLayout()
        for key, value in data_show.items():
            label = QLabel(f'{key}: {value}')
            layout.addWidget(label)
        dialog.setLayout(layout)
        dialog.exec_()
        print('done')



    def show_juhe_table(self):
        db = Database()
        arr = db.get_news_wy()

        data = []
        for item in arr:
            data.append({
                'nid': item[0],
                'sid': item[1],
                'cid': item[2],
                'title': item[3],
                'time': item[4],
                'content': item[5],
                'link': item[6],
                'detail': item[7],
                'source': item[8],
                'imgurl': item[9],
                'tienum': item[10],
                'keywords': item[11]
            })

        import pandas as pd
        import matplotlib.pyplot as plt

        plt.rcParams['font.sans-serif'] = ['SimHei']

        # 数据预处理
        df = pd.DataFrame(data)
        df['time'] = pd.to_datetime(df['time'], format='%m/%d/%Y %H:%M:%S')
        df['tienum'] = pd.to_numeric(df['tienum'])

        plt.figure(figsize=(14, 10))

        # 子图1：新闻时效性分析（24小时分布）
        plt.subplot(2, 1, 1)
        hourly_dist = df['time'].dt.hour.value_counts().sort_index()
        bars = plt.bar(hourly_dist.index, hourly_dist.values, color='#4E79A7')
        plt.xticks(range(24))
        plt.title('24小时新闻发布分布', fontsize=14, pad=20)
        plt.xlabel('发布时间（小时）')
        plt.ylabel('新闻数量')

        # 添加数据标签
        for bar in bars:
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width() / 2., height,
                     f'{int(height)}', ha='center', va='bottom')

        # 子图2：新闻传播热度分析
        plt.subplot(2, 2, 3)
        source_dist = df['source'].value_counts()[:5]
        explode = [0.1, 0, 0, 0, 0]
        plt.pie(source_dist, labels=source_dist.index, autopct='%1.1f%%',
                startangle=90, colors=plt.cm.Pastel1.colors, explode=explode)
        plt.title('TOP5新闻来源分布', fontsize=12)

        plt.subplot(2, 2, 4)
        top_news = df.nlargest(5, 'tienum')[['title', 'tienum']]
        top_news['short_title'] = top_news['title'].apply(lambda x: x[:15] + '...')
        plt.barh(top_news['short_title'], top_news['tienum'], color='#E15759')
        plt.title('热点新闻TOP5（评论数）', fontsize=12)
        plt.xlabel('评论量')
        plt.tight_layout()

        plt.savefig('news_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()
        print('done')

        # 给label_10填充news_analysis.png图片
        # 图片大小自适应lalel大小
        self.label_10.setScaledContents(True)
        self.label_10.setPixmap(QPixmap("news_analysis.png"))

    def show_data_news(self):
        data_news = Database().get_news()

        layout = QVBoxLayout()
        layout.addWidget(self.tableWidget)
        self.setLayout(layout)

        self.load_data(data_news)

    def load_data(self, data):
        self.tableWidget.clear()
        if not data:
            return

        # 添加“操作”列到表头
        headers = ["操作"] + ["nid", "title", "time", "source", "tienum", "link", "keywords"]

        # 设置表格维度
        self.tableWidget.setRowCount(len(data))
        self.tableWidget.setColumnCount(len(headers))
        self.tableWidget.setHorizontalHeaderLabels(headers)

        # 填充数据
        for row_idx, row_data in enumerate(data):
            # 在首列添加删除按钮
            delete_btn = QPushButton("删除")
            delete_btn.clicked.connect(self.handle_delete_clicked)  # 连接点击信号
            self.tableWidget.setCellWidget(row_idx, 0, delete_btn)

            # 填充其他列的数据
            for col_idx in range(1, len(headers)):
                key = headers[col_idx]
                value = str(row_data.get(key, ""))
                item = QTableWidgetItem(value)
                item.setTextAlignment(Qt.AlignCenter)
                self.tableWidget.setItem(row_idx, col_idx, item)

        # 自适应列宽
        self.tableWidget.resizeColumnsToContents()

    def handle_delete_clicked(self):
        # 获取被点击的按钮
        button = self.sender()
        if button:
            # 找到按钮所在的行
            pos = button.pos()
            index = self.tableWidget.indexAt(pos)
            if index.isValid():
                row = index.row()

                # 查找“nid”所在的列索引
                nid_col = -1
                for col in range(self.tableWidget.columnCount()):
                    header = self.tableWidget.horizontalHeaderItem(col)
                    if header and header.text() == "nid":
                        nid_col = col
                        break
                if nid_col == -1:
                    print("错误：未找到nid列")
                    return

                # 获取nid值并从数据库删除
                nid_item = self.tableWidget.item(row, nid_col)
                if nid_item:
                    nid = nid_item.text()
                    Database().delete_news(nid)  # 确保Database类有delete_news方法

                # 从表格中移除行
                self.tableWidget.removeRow(row)

    def handle_update_clicked(self):

        # 获取列索引
        headers = [self.tableWidget.horizontalHeaderItem(col).text() for col in
                   range(self.tableWidget.columnCount())]
        nid_col = headers.index("nid")

        # 遍历所有行
        for row in range(self.tableWidget.rowCount()):
            # 获取各列数据
            data_n = {}
            data_n['nid'] = str(self.tableWidget.item(row, nid_col).text())
            data_n['title'] = self.tableWidget.item(row, headers.index("title")).text()
            data_n['time'] = self.tableWidget.item(row, headers.index("time")).text()
            data_n['source'] = self.tableWidget.item(row, headers.index("source")).text()
            data_n['tienum'] = self.tableWidget.item(row, headers.index("tienum")).text()
            data_n['link'] = self.tableWidget.item(row, headers.index("link")).text()
            data_n['keywords'] = self.tableWidget.item(row, headers.index("keywords")).text()

            # print(data_n)

            # 执行更新
            Database().update_news(data_n)

        QMessageBox.information(self, "成功", "数据更新完成！")
        # self.show_data_news()  # 刷新表格

        # try:
        #
        #
        # except Exception as e:
        #     QMessageBox.critical(self, "错误", f"更新失败: {str(e)}")





    def generate_wordcloud_and_piechart(self):
        """按新闻条数统计来源占比，标题文本仅用于生成词云。"""
        db = Database()
        try:
            wy_data = db.get_news_wy()
            xl_data = db.get_news_xl()
        finally:
            db.close()

        self._show_wordcloud(self.wordcloud_wy, wy_data, "wordcloud_wy.png")
        self._show_wordcloud(self.wordcloud_xl, xl_data, "wordcloud_xl.png")
        if not wy_data and not xl_data:
            self.label_9.setText("暂无新闻")
            return

        pie_chart = self.generate_pie_chart(len(wy_data), len(xl_data))
        self.label_9.setScaledContents(True)
        self.label_9.setPixmap(QPixmap(pie_chart))

    @staticmethod
    def _show_wordcloud(label, rows, output):
        titles = ((row[3] or "").strip() for row in rows)
        text = " ".join(title for title in titles if title)
        cloud = WordCloud(font_path="simhei.ttf", width=200, height=150, background_color="white")
        frequencies = cloud.process_text(text)
        if not frequencies:
            label.setText("暂无可用标题")
            return

        cloud.generate_from_frequencies(frequencies)
        cloud.to_file(output)
        label.setPixmap(QPixmap(output))

    def generate_pie_chart(self, wy_count, xl_count):
        """生成网易和新浪的新闻数量占比饼图。"""
        plt.rcParams['font.family'] = 'SimHei'
        fig, ax = plt.subplots()
        try:
            ax.pie([wy_count, xl_count], labels=['网易', '新浪'], autopct='%1.1f%%', startangle=90)
            fig.savefig("pie_chart.png")
        finally:
            plt.close(fig)
        return "pie_chart.png"

    def cralwer_wy(self):
        """爬取网易新闻"""
        from wangyi_crawler import get_data
        db = Database()
        db.save_news(get_data('https://temp.163.com/special/00804KVA/cm_guonei_0{}.js?callback=data_callback', 3))
        print('网易新闻爬取完毕！')
        # 弹出一个对话框，提示网易新闻爬取完毕
        dialog = QDialog()
        dialog.setWindowTitle('提示')
        label = QLabel(dialog)
        label.setText('网易新闻爬取完毕！')
        # 去除对话框的问号图标
        dialog.setWindowFlags(Qt.WindowCloseButtonHint)
        dialog.resize(200, 100)
        dialog.exec_()

    def cralwer_xl(self):
        """爬取新浪财经新闻"""
        from xinlang_crawler import xl_crawler
        xl_crawler()
        print('新浪财经新闻爬取完毕！')
        # 弹出一个对话框，提示新浪财经新闻爬取完毕
        dialog = QDialog()
        dialog.setWindowTitle('提示')
        label = QLabel(dialog)
        label.setText('新浪财经新闻爬取完毕！')
        # 去除对话框的问号图标
        dialog.setWindowFlags(Qt.WindowCloseButtonHint)
        dialog.resize(200, 100)
        dialog.exec_()




