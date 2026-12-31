"""Run with python -m unittest test_source_charts. Does not connect to MySQL."""
from contextlib import ExitStack
import unittest
from unittest.mock import Mock, call, patch

from MyWindow import MyWindow


class SourceCharts(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.db = stack.enter_context(patch("MyWindow.Database")).return_value
        self.cloud = stack.enter_context(patch("MyWindow.WordCloud")).return_value
        self.cloud.process_text.side_effect = lambda text: {text: 1} if text.strip() else {}
        stack.enter_context(patch("MyWindow.QPixmap"))
        self.view = Mock()
        self.view._show_wordcloud = MyWindow._show_wordcloud

    def render(self, wy, xl):
        self.db.get_news_wy.return_value = [(i, 1, 0, t) for i, t in enumerate(wy)]
        self.db.get_news_xl.return_value = [(i, 2, 0, t) for i, t in enumerate(xl)]
        MyWindow.generate_wordcloud_and_piechart(self.view)

    def test_pie_counts_rows_and_keeps_title_boundaries(self):
        self.render(["今日要闻", "第二条"], ["标题 里 有 空格"])
        self.view.generate_pie_chart.assert_called_once_with(2, 1)
        self.cloud.process_text.assert_has_calls([call("今日要闻 第二条"), call("标题 里 有 空格")])
        self.db.close.assert_called_once()

    def test_empty_source(self):
        self.render([], ["有新闻"])
        self.view.generate_pie_chart.assert_called_once_with(0, 1)
        self.view.wordcloud_wy.setText.assert_called_once()
        self.view.wordcloud_xl.setPixmap.assert_called_once()

    def test_unusable_titles_still_count_as_articles(self):
        self.cloud.process_text.side_effect = lambda text: {}
        self.render([None, "  "], ["！！"])
        self.view.generate_pie_chart.assert_called_once_with(2, 1)
        self.cloud.generate_from_frequencies.assert_not_called()
        self.view.wordcloud_wy.setText.assert_called_once()
        self.view.wordcloud_xl.setText.assert_called_once()

    def test_no_articles_clears_previous_images(self):
        self.render([], [])
        self.view.generate_pie_chart.assert_not_called()
        self.view.label_9.setText.assert_called_once()
        self.view.wordcloud_wy.setText.assert_called_once()
        self.view.wordcloud_xl.setText.assert_called_once()

    def test_close_database_on_error(self):
        self.db.get_news_xl.side_effect = RuntimeError("offline")
        with self.assertRaises(RuntimeError):
            self.render(["新闻"], [])
        self.db.close.assert_called_once()

    def test_close_pie_figure_on_save_error(self):
        with patch("MyWindow.plt") as plt:
            fig, ax = Mock(), Mock()
            plt.subplots.return_value = fig, ax
            fig.savefig.side_effect = OSError("read-only")
            with self.assertRaises(OSError):
                MyWindow.generate_pie_chart(self.view, 3, 1)
            self.assertEqual(ax.pie.call_args.args[0], [3, 1])
            plt.close.assert_called_once_with(fig)
