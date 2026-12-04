from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QAbstractItemView

from src.repository import SQLiteRepository
from src.service import WittvolvedService
from src.window import DiscoveryWindow


class DiscoveryGuiTest(unittest.TestCase):
    def test_student_walkthrough(self):
        app = QApplication.instance() or QApplication([])
        app.setQuitOnLastWindowClosed(False)
        now = datetime(2030, 1, 10, 10)
        with TemporaryDirectory() as directory:
            repository = SQLiteRepository(Path(directory) / "gui.db")
            repository.initialize(now)
            window = DiscoveryWindow(WittvolvedService(repository, lambda: now))
            self.addCleanup(window.close)
            window.show()
            app.processEvents()

            self.assertEqual(window.catalog.rowCount(), 3)
            self.assertEqual(window.catalog.editTriggers(), QAbstractItemView.EditTrigger.NoEditTriggers)
            for query in (" CHESS ", "hess", "games"):
                with self.subTest(query=query):
                    window.query.setText(query)
                    QTest.keyClick(window.query, Qt.Key.Key_Return)
                    self.assertEqual(window.catalog.rowCount(), 1)
                    self.assertEqual(window.catalog.item(0, 0).text(), "Chess Club")

            chess_cell = window.catalog.visualItemRect(window.catalog.item(0, 0)).center()
            QTest.mouseClick(window.catalog.viewport(), Qt.MouseButton.LeftButton, pos=chess_cell)
            self.assertEqual(window.detail_title.text(), "Chess Club")
            self.assertEqual(window.description.text(), "Play casual games and learn new openings.")
            self.assertEqual(window.tags.text(), "games, strategy")
            self.assertEqual(window.activity.text(), "Active")
            self.assertEqual(window.contact.text(), "chess@example.org")
            self.assertEqual(window.events.rowCount(), 2)
            self.assertEqual(
                [window.events.item(0, column).text() for column in range(4)],
                ["2030-01-12", "17:00", "Beginner Chess Meetup", "Library Commons"],
            )
            self.assertEqual(window.events.item(1, 2).text(), "Open Chess Night")

            window.query.setText("zzzz")
            QTest.mouseClick(window.search_button, Qt.MouseButton.LeftButton)
            self.assertEqual(window.catalog.rowCount(), 0)
            self.assertIn("No clubs match", window.feedback.text())
            self.assertFalse(window.detail_panel.isVisible())

            window.query.clear()
            QTest.keyClick(window.query, Qt.Key.Key_Return)
            self.assertEqual(window.catalog.rowCount(), 3)
            window.catalog.selectRow(2)
            self.assertEqual(window.detail_title.text(), "Photography Club")
            self.assertTrue(window.event_feedback.isVisible())
            self.assertFalse(window.events.isVisible())
