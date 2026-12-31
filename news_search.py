"""Read-only search over one snapshot of the news database."""
from PyQt5.QtCore import QSortFilterProxyModel, Qt
from PyQt5.QtGui import QStandardItem, QStandardItemModel
from PyQt5.QtWidgets import (
    QAbstractItemView, QComboBox, QDialog, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QSpinBox, QTableView, QVBoxLayout,
)


def comment_count(value):
    try:
        count = int(str(value).strip().replace(",", ""))
    except ValueError:
        return None
    return count if count >= 0 else None


class NewsFilter(QSortFilterProxyModel):
    terms = ()
    source = None
    minimum = 0

    def lessThan(self, left, right):
        if left.column() == 3:
            # Qt's default descending order puts invalid values above known counts.
            a, b = left.data(), right.data()
            if a is None or b is None:
                if a is None and b is None:
                    return False
                return a is None if self.sortOrder() == Qt.DescendingOrder else b is None
        return super().lessThan(left, right)

    def filterAcceptsRow(self, row, parent):
        first = self.sourceModel().index(row, 0, parent)
        text, source, comments = first.data(Qt.UserRole)
        return (
            (self.source is None or self.source == source)
            and (not self.minimum or (comments is not None and comments >= self.minimum))
            and all(term in text for term in self.terms)
        )


class NewsSearchDialog(QDialog):
    def __init__(self, articles, parent=None):
        super().__init__(parent)
        self.setWindowTitle("组合检索 · 只读")
        self.resize(960, 540)
        layout = QVBoxLayout(self)
        filters = QHBoxLayout()
        layout.addLayout(filters)
        self.query = QLineEdit()
        self.query.setPlaceholderText("搜索标题和关键词，用空格分隔多个条件")
        self.query.setClearButtonEnabled(True)
        self.source = QComboBox()
        self.source.addItem("全部来源", None)
        self.minimum = QSpinBox()
        self.minimum.setRange(0, 2147483647)
        self.minimum.setSpecialValueText("不限")
        self.reset = QPushButton("重置")
        self.reset.setAutoDefault(False)
        filters.addWidget(self.query, 1)
        filters.addWidget(self.source)
        filters.addWidget(QLabel("最低评论数"))
        filters.addWidget(self.minimum)
        filters.addWidget(self.reset)

        model = QStandardItemModel(self)
        model.setHorizontalHeaderLabels(["新闻标题", "来源", "发布时间", "评论数", "链接"])
        sources = set()
        for article in articles:
            title = str(article.get("title") or "")
            source = str(article.get("source") or "").strip() or "未标注来源"
            sources.add(source)
            comments = comment_count(article.get("tienum"))
            count = QStandardItem()
            if comments is not None:
                count.setData(comments, Qt.DisplayRole)
            first = QStandardItem(title)
            text = (title + " " + str(article.get("keywords") or "")).casefold()
            first.setData((text, source, comments), Qt.UserRole)
            model.appendRow([
                first, QStandardItem(source), QStandardItem(str(article.get("time") or "")),
                count, QStandardItem(str(article.get("link") or "")),
            ])
        for name in sorted(sources):
            self.source.addItem(name, name)

        self.proxy = NewsFilter(self)
        self.proxy.setSourceModel(model)
        self.table = QTableView()
        self.table.setModel(self.proxy)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.setSortingEnabled(True)
        self.table.sortByColumn(3, Qt.DescendingOrder)
        self.table.setColumnWidth(0, 345)
        self.table.setColumnWidth(2, 170)
        self.table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.table)
        self.status = QLabel()
        layout.addWidget(self.status)
        self.query.textChanged.connect(self.apply_filters)
        self.source.currentIndexChanged.connect(self.apply_filters)
        self.minimum.valueChanged.connect(self.apply_filters)
        self.reset.clicked.connect(self.clear_filters)
        self.apply_filters()

    def apply_filters(self):
        self.proxy.terms = self.query.text().casefold().split()
        self.proxy.source = self.source.currentData()
        self.proxy.minimum = self.minimum.value()
        self.proxy.invalidateFilter()
        total = self.proxy.sourceModel().rowCount()
        self.status.setText(f"匹配 {self.proxy.rowCount()} / {total} 条新闻 · 点击表头排序")

    def clear_filters(self):
        self.query.clear()
        self.source.setCurrentIndex(0)
        self.minimum.setValue(0)
        self.query.setFocus()
