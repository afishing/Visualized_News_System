"""Run with python -m unittest test_news_search. No database or network required."""
import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QApplication, QAbstractItemView

from news_search import NewsSearchDialog


app = QApplication.instance() or QApplication([])


class SearchTests(unittest.TestCase):
    def setUp(self):
        self.dialog = NewsSearchDialog([
            dict(title="AI 新闻", source="甲", keywords="教育", tienum="9"),
            dict(title="AI 进展", source="乙", keywords="教育", tienum="120"),
            dict(title="交通", source="甲", keywords="科技", tienum="2,015"),
            dict(title=None, source=None, keywords=None, tienum="未知"),
        ])
        self.addCleanup(self.dialog.close)

    def test_numeric_sort_and_read_only(self):
        d = self.dialog
        self.assertEqual(d.table.editTriggers(), QAbstractItemView.NoEditTriggers)
        self.assertEqual(d.proxy.index(0, 0).data(), "交通")
        d.table.sortByColumn(3, Qt.AscendingOrder)
        self.assertEqual([d.proxy.index(i, 3).data() for i in range(4)], [9, 120, 2015, None])

    def test_combined_filters_and_reset(self):
        d = self.dialog
        d.query.setText("ai 教育")
        self.assertEqual(d.proxy.rowCount(), 2)
        d.source.setCurrentText("甲")
        self.assertEqual(d.proxy.rowCount(), 1)
        d.minimum.setValue(10)
        self.assertEqual(d.proxy.rowCount(), 0)
        self.assertIn("0 / 4", d.status.text())
        d.reset.click()
        self.assertEqual(d.proxy.rowCount(), 4)

    def test_missing_fields_and_literal_text(self):
        d = self.dialog
        d.source.setCurrentText("未标注来源")
        self.assertEqual(d.proxy.rowCount(), 1)
        d.minimum.setValue(1)
        self.assertEqual(d.proxy.rowCount(), 0)
        d.reset.click()
        d.query.setText(".*")
        self.assertEqual(d.proxy.rowCount(), 0)

    def test_empty_database(self):
        d = NewsSearchDialog([])
        self.addCleanup(d.close)
        d.query.setText("科技")
        self.assertIn("0 / 0", d.status.text())
