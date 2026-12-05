from collections.abc import Callable
from datetime import datetime, timedelta

from PySide6.QtCore import QDate, QTime, Qt
from PySide6.QtWidgets import (
    QDateEdit, QDialog, QDialogButtonBox, QFormLayout, QLabel, QLineEdit,
    QPlainTextEdit, QTimeEdit, QVBoxLayout, QWidget,
)

from .domain import (
    AccessDenied, ClubProfile, Event, EventFields, InvalidEvent, NotFound, ProfileChanges,
    StorageError,
)


class EditDialog(QDialog):
    """Keep entered values visible after a failed save."""

    def __init__(self, parent: QWidget, title: str):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setMinimumWidth(420)
        layout = QVBoxLayout(self)
        self.form = QFormLayout()
        layout.addLayout(self.form)
        self.error = QLabel()
        self.error.setWordWrap(True)
        self.error.setTextFormat(Qt.TextFormat.PlainText)
        self.error.hide()
        layout.addWidget(self.error)
        self.buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        self.buttons.button(QDialogButtonBox.StandardButton.Save).setObjectName("primaryAction")
        self.buttons.rejected.connect(self.reject)
        layout.addWidget(self.buttons)

    def submit(self, save: Callable[[], object], fields: dict[str, QWidget]) -> None:
        try:
            save()
        except InvalidEvent as error:
            self.error.setText(str(error))
            self.error.show()
            fields[error.field].setFocus()
        except (AccessDenied, NotFound, StorageError) as error:
            self.error.setText(str(error))
            self.error.show()
        else:
            self.accept()


class ProfileDialog(EditDialog):
    def __init__(
        self, parent: QWidget, profile: ClubProfile, save: Callable[[ProfileChanges], None]
    ):
        super().__init__(parent, f"Edit {profile.name} profile")
        self.description = QPlainTextEdit(profile.description)
        self.tags = QPlainTextEdit("\n".join(profile.tags))
        self.description.setFixedHeight(82)
        self.tags.setFixedHeight(72)
        self.activity = QLineEdit(profile.activity_status)
        self.contact = QLineEdit(profile.contact_info)
        self.form.addRow("Description", self.description)
        self.form.addRow("Tags (one per line)", self.tags)
        self.form.addRow("Activity status", self.activity)
        self.form.addRow("Contact", self.contact)
        self.buttons.accepted.connect(lambda: self.submit(lambda: save(self.changes()), {}))

    def changes(self) -> ProfileChanges:
        tags = tuple(
            line.strip() for line in self.tags.toPlainText().splitlines() if line.strip()
        )
        return ProfileChanges(
            self.description.toPlainText(), tags, self.activity.text(), self.contact.text()
        )


class EventDialog(EditDialog):
    def __init__(
        self, parent: QWidget, save: Callable[[EventFields], object], event: Event | None = None
    ):
        super().__init__(parent, "Edit event" if event else "Add event")
        starts = event.starts_local if event else (datetime.now() + timedelta(days=1)).replace(
            hour=17, minute=0, second=0, microsecond=0
        )
        self.title = QLineEdit(event.title if event else "")
        self.date = QDateEdit()
        self.date.setDateRange(QDate(1, 1, 1), QDate(9999, 12, 31))
        self.date.setDate(QDate(starts.year, starts.month, starts.day))
        self.date.setDisplayFormat("yyyy-MM-dd")
        self.date.setCalendarPopup(True)
        self.time = QTimeEdit(QTime(starts.hour, starts.minute, starts.second))
        self.time.setDisplayFormat("HH:mm:ss")
        self.location = QLineEdit(event.location if event else "")
        self.form.addRow("Title", self.title)
        self.form.addRow("Date", self.date)
        self.form.addRow("Local time", self.time)
        self.form.addRow("Location", self.location)
        fields = {"title": self.title, "date": self.date, "time": self.time, "location": self.location}
        self.buttons.accepted.connect(lambda: self.submit(lambda: save(self.fields()), fields))

    def fields(self) -> EventFields:
        return EventFields(
            self.title.text(), self.date.date().toString("yyyy-MM-dd"),
            self.time.time().toString("HH:mm:ss"), self.location.text(),
        )
