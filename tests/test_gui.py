from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PySide6.QtCore import QDate, QEvent, Qt, QTime, QTimer
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QAbstractItemView, QDialogButtonBox

from src.domain import ProfileChanges
from src.edit_dialogs import EventDialog, ProfileDialog
from src.repository import SQLiteRepository
from src.service import WittvolvedService
from src.window import DiscoveryWindow


class DiscoveryGuiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Keep one Qt application alive across both tests and their cleanups.
        cls.app = QApplication.instance() or QApplication([])
        cls.app.setQuitOnLastWindowClosed(False)

    def dispose(self, window):
        window.close()
        window.deleteLater()
        QApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)

    def test_long_description_can_be_scrolled_without_clipping(self):
        now = datetime(2030, 1, 10, 10)
        with TemporaryDirectory() as directory:
            repository = SQLiteRepository(Path(directory) / "gui.db")
            repository.initialize(now)
            service = WittvolvedService(repository, lambda: now)
            description = ("A longer club description with details for prospective members. " * 32).strip()
            service.update_profile(2, 1, ProfileChanges(description, ("games",), "Active", "demo@example.org"))
            window = DiscoveryWindow(service)
            self.addCleanup(self.dispose, window)
            window.resize(720, 520)
            window.show()
            window.catalog.selectRow(0)
            QTest.qWait(20)
            label = window.description
            self.assertEqual(label.text(), description)
            self.assertGreaterEqual(label.height(), label.heightForWidth(label.width()))
            scrollbar = window.detail_scroll.verticalScrollBar()
            self.assertGreater(scrollbar.maximum(), 0)
            scrollbar.setValue(scrollbar.maximum())
            window.catalog.selectRow(1)
            QTest.qWait(20)
            self.assertEqual(scrollbar.value(), 0)
            self.assertEqual(scrollbar.maximum(), 0)

    def edit_dialog(self, button, expected_type, enter_values):
        failures = []

        def interact():
            dialog = QApplication.activeModalWidget()
            try:
                self.assertIsInstance(dialog, expected_type)
                save_button = dialog.buttons.button(QDialogButtonBox.StandardButton.Save)
                enter_values(dialog, save_button)
            except Exception as error:
                failures.append(error)
            finally:
                if dialog is not None and dialog.isVisible():
                    dialog.reject()

        QTimer.singleShot(0, interact)
        QTest.mouseClick(button, Qt.MouseButton.LeftButton)
        if failures:
            raise failures[0]

    def test_student_walkthrough(self):
        now = datetime(2030, 1, 10, 10)
        with TemporaryDirectory() as directory:
            repository = SQLiteRepository(Path(directory) / "gui.db")
            repository.initialize(now)
            window = DiscoveryWindow(WittvolvedService(repository, lambda: now))
            self.addCleanup(self.dispose, window)
            window.show()
            self.app.processEvents()

            self.assertEqual(window.catalog.rowCount(), 3)
            self.assertEqual(window.catalog.editTriggers(), QAbstractItemView.EditTrigger.NoEditTriggers)
            for query in (" CHESS ", "hess", "games"):
                with self.subTest(query=query):
                    window.query.setText(query)
                    QTest.keyClick(window.query, Qt.Key.Key_Return)
                    self.assertEqual(window.catalog.rowCount(), 1)
                    self.assertEqual(window.catalog.item(0, 0).text(), "Chess Club")

            chess_cell = window.catalog.visualItemRect(window.catalog.item(0, 1)).center()
            QTest.mouseClick(window.catalog.viewport(), Qt.MouseButton.LeftButton, pos=chess_cell)
            self.assertEqual(window.detail_title.text(), "Chess Club")
            self.assertEqual(window.description.text(), "Play casual games and learn new openings.")
            self.assertEqual(window.tags.tags, ("games", "strategy"))
            self.assertGreater(window.tags.heightForWidth(80), window.tags.heightForWidth(240))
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

    def test_leader_round_trip_through_dialogs(self):
        now = datetime(2030, 1, 10, 10)
        with TemporaryDirectory() as directory:
            path = Path(directory) / "gui.db"
            repository = SQLiteRepository(path)
            repository.initialize(now)
            window = DiscoveryWindow(WittvolvedService(repository, lambda: now))
            self.addCleanup(self.dispose, window)
            window.resize(720, 520)
            window.show()
            self.app.processEvents()
            window.catalog.selectRow(0)
            self.assertTrue(window.leader_actions.isHidden())
            window.identity.setCurrentIndex(window.identity.findData(2))
            self.assertTrue(window.leader_actions.isVisible())
            self.assertFalse(window.edit_event.isEnabled())
            self.assertEqual(window.events.item(0, 2).text(), "Chess Practice")
            window.catalog.selectRow(1)
            self.assertTrue(window.leader_actions.isHidden())
            window.catalog.selectRow(0)

            def update_profile(dialog, save):
                dialog.description.setPlainText("Friday drop-in games")
                dialog.tags.setPlainText("games\nstrategy\nchess\nfriday game night\nbeginner friendly")
                QTest.mouseClick(save, Qt.MouseButton.LeftButton)

            self.edit_dialog(window.edit_profile, ProfileDialog, update_profile)
            self.assertEqual(window.description.text(), "Friday drop-in games")
            tags = ("games", "strategy", "chess", "friday game night", "beginner friendly")
            self.assertEqual(window.catalog.cellWidget(0, 1).tags, tags)

            def add_event(dialog, save):
                dialog.location.setText("Library")
                dialog.date.setDate(QDate(2030, 1, 13))
                dialog.time.setTime(QTime(18, 0))
                QTest.mouseClick(save, Qt.MouseButton.LeftButton)
                self.assertTrue(dialog.isVisible())
                self.assertEqual(dialog.error.text(), "Enter an event title.")
                self.assertEqual(window.events.rowCount(), 3)
                dialog.title.setText("Friday workshop")
                QTest.mouseClick(save, Qt.MouseButton.LeftButton)

            self.edit_dialog(window.add_event, EventDialog, add_event)
            row = next(
                row for row in range(window.events.rowCount())
                if window.events.item(row, 2).text() == "Friday workshop"
            )
            window.events.selectRow(row)
            self.assertTrue(window.edit_event.isEnabled())

            def update_event(dialog, save):
                self.assertEqual(dialog.title.text(), "Friday workshop")
                dialog.location.setText("Student Center")
                QTest.mouseClick(save, Qt.MouseButton.LeftButton)

            self.edit_dialog(window.edit_event, EventDialog, update_event)
            window.identity.setCurrentIndex(window.identity.findData(1))
            self.assertTrue(window.leader_actions.isHidden())
            self.assertEqual(window.description.text(), "Friday drop-in games")
            QTest.qWait(20)
            self.assertEqual(window.tags.tags, tags)
            self.assertGreater(
                window.tags.heightForWidth(window.tags.width()), window.tags.heightForWidth(700)
            )
            self.assertGreaterEqual(window.tags.height(), window.tags.heightForWidth(window.tags.width()))
            self.assertEqual(window.events.rowCount(), 3)
            self.assertEqual(window.events.item(1, 3).text(), "Student Center")

            window.close()
            reopened = SQLiteRepository(path)
            reopened.initialize(now)
            student = DiscoveryWindow(WittvolvedService(reopened, lambda: now))
            self.addCleanup(self.dispose, student)
            student.catalog.selectRow(0)
            self.assertEqual(student.identity.currentData(), 1)
            self.assertEqual(student.description.text(), "Friday drop-in games")
            self.assertEqual(student.events.item(1, 3).text(), "Student Center")
