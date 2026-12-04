from PySide6.QtCore import QSignalBlocker, Qt
from PySide6.QtWidgets import (
    QAbstractItemView, QFormLayout, QHBoxLayout, QHeaderView, QLabel, QLineEdit,
    QMainWindow, QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)

from .domain import ClubDetail, NotFound, StorageError
from .service import WittvolvedService


class DiscoveryWindow(QMainWindow):
    def __init__(self, service: WittvolvedService):
        super().__init__()
        self.service = service
        self.setWindowTitle("Wittvolved")
        self.resize(1040, 590)

        central = QWidget()
        self.setCentralWidget(central)
        columns = QHBoxLayout(central)
        columns.setContentsMargins(20, 20, 20, 20)
        columns.setSpacing(24)
        catalog_column = QVBoxLayout()
        details_column = QVBoxLayout()
        columns.addLayout(catalog_column, 2)
        columns.addLayout(details_column, 3)

        catalog_column.addWidget(QLabel("<b>Club catalog</b>"))
        search_row = QHBoxLayout()
        self.query = QLineEdit()
        self.query.setPlaceholderText("Search by club name or tag")
        self.query.setAccessibleName("Club name or tag")
        self.search_button = QPushButton("Search")
        search_row.addWidget(self.query)
        search_row.addWidget(self.search_button)
        catalog_column.addLayout(search_row)

        self.feedback = QLabel()
        self.feedback.setWordWrap(True)
        catalog_column.addWidget(self.feedback)
        self.catalog = self._table(["Club", "Tags"])
        catalog_column.addWidget(self.catalog, 1)

        self.detail_title = QLabel()
        self.detail_title.setTextFormat(Qt.TextFormat.PlainText)
        self.detail_title.setWordWrap(True)
        title_font = self.detail_title.font()
        title_font.setBold(True)
        title_font.setPointSize(title_font.pointSize() + 4)
        self.detail_title.setFont(title_font)
        details_column.addWidget(self.detail_title)

        self.detail_panel = QWidget()
        detail_layout = QVBoxLayout(self.detail_panel)
        detail_layout.setContentsMargins(0, 0, 0, 0)
        profile = QFormLayout()
        self.description = self._profile_field(profile, "Description")
        self.tags = self._profile_field(profile, "Tags")
        self.activity = self._profile_field(profile, "Activity status")
        self.contact = self._profile_field(profile, "Contact")
        detail_layout.addLayout(profile)
        detail_layout.addWidget(QLabel("<b>Upcoming events</b>"))
        self.event_feedback = QLabel("No upcoming events.")
        detail_layout.addWidget(self.event_feedback)
        self.events = self._table(["Date", "Time", "Event", "Location"])
        for column in (0, 1):
            self.events.horizontalHeader().setSectionResizeMode(
                column, QHeaderView.ResizeMode.ResizeToContents
            )
        detail_layout.addWidget(self.events, 1)
        details_column.addWidget(self.detail_panel, 1)

        self.search_button.clicked.connect(self._search)
        self.query.returnPressed.connect(self._search)
        self.catalog.itemSelectionChanged.connect(self._open_selected_club)
        self._search()
        self.query.setFocus()

    @staticmethod
    def _table(columns: list[str]) -> QTableWidget:
        table = QTableWidget(0, len(columns))
        table.setHorizontalHeaderLabels(columns)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.verticalHeader().hide()
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        table.setAlternatingRowColors(True)
        return table

    @staticmethod
    def _profile_field(form: QFormLayout, name: str) -> QLabel:
        field = QLabel()
        field.setTextFormat(Qt.TextFormat.PlainText)
        field.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        field.setWordWrap(True)
        form.addRow(name, field)
        return field

    def _clear_detail(self, message: str = "Select a club to view its profile."):
        self.detail_title.setText(message)
        self.detail_panel.hide()

    def _search(self):
        self._clear_detail()
        self.feedback.clear()
        with QSignalBlocker(self.catalog):
            self.catalog.clearSelection()
            self.catalog.setRowCount(0)
            try:
                clubs = self.service.search_clubs(self.query.text())
            except StorageError:
                self.feedback.setText("Could not load the club catalog.")
                return
            self.catalog.setRowCount(len(clubs))
            for row, club in enumerate(clubs):
                name = QTableWidgetItem(club.name)
                name.setData(Qt.ItemDataRole.UserRole, club.club_id)
                self.catalog.setItem(row, 0, name)
                self.catalog.setItem(row, 1, QTableWidgetItem(", ".join(club.tags)))
        if not clubs:
            self.feedback.setText("No clubs match your search.")
            self._clear_detail("Try another club name or tag.")

    def _open_selected_club(self):
        selected = self.catalog.selectionModel().selectedRows()
        if not selected:
            self._clear_detail()
            return
        club_id = selected[0].data(Qt.ItemDataRole.UserRole)
        try:
            details = self.service.get_club(club_id)
        except NotFound:
            self._clear_detail("That club is no longer available. Search again.")
        except StorageError:
            self._clear_detail("Could not load this club.")
        else:
            self._show_detail(details)

    def _show_detail(self, details: ClubDetail):
        profile = details.profile
        self.detail_title.setText(profile.name)
        self.description.setText(profile.description)
        self.tags.setText(", ".join(profile.tags))
        self.activity.setText(profile.activity_status)
        self.contact.setText(profile.contact_info)

        self.events.setRowCount(len(details.upcoming_events))
        for row, event in enumerate(details.upcoming_events):
            values = (
                event.starts_local.date().isoformat(),
                event.starts_local.strftime("%H:%M"),
                event.title,
                event.location,
            )
            for column, value in enumerate(values):
                self.events.setItem(row, column, QTableWidgetItem(value))
        self.events.setVisible(bool(details.upcoming_events))
        self.event_feedback.setVisible(not details.upcoming_events)
        self.detail_panel.show()
