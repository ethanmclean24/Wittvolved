from PySide6.QtCore import QSignalBlocker, Qt, QTimer
from PySide6.QtWidgets import (
    QAbstractItemView, QComboBox, QDialog, QFormLayout, QFrame, QHBoxLayout, QHeaderView,
    QLabel, QLineEdit, QMainWindow, QPushButton, QScrollArea, QTableWidget, QTableWidgetItem,
    QVBoxLayout, QWidget,
)

from .domain import AccessDenied, ClubDetail, Event, EventFields, NotFound, StorageError
from .edit_dialogs import EventDialog, ProfileDialog
from .service import WittvolvedService
from .tag_chips import TagChips


class ProfileDescription(QLabel):
    """Reserve the full wrapped text height inside the profile scroll area."""

    def setText(self, text: str) -> None:
        super().setText(text)
        self._fit_text()

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if event.size().width() != event.oldSize().width():
            self._fit_text()

    def _fit_text(self) -> None:
        # QLabel includes its minimum height in heightForWidth().
        self.setMinimumHeight(0)
        self.setMinimumHeight(max(0, self.heightForWidth(max(1, self.width()))))


class DiscoveryWindow(QMainWindow):
    def __init__(self, service: WittvolvedService):
        super().__init__()
        self.service = service
        self.detail: ClubDetail | None = None
        self.visible_events: tuple[Event, ...] = ()
        self.setWindowTitle("Wittvolved")
        self.resize(1040, 590)
        # Crimson and white sampled from the Wittvolved logo. Retain the native
        # palette for the catalog, forms, and surrounding light or dark surfaces.
        self.setStyleSheet("""
            QLabel#wittvolvedBrand, QPushButton#primaryAction {
                background: #8c0101; color: white; border-radius: 5px;
            }
            QLabel#wittvolvedBrand { padding: 8px 15px; font-weight: bold; }
            QPushButton#primaryAction { padding: 5px 13px; }
            QPushButton#primaryAction:hover { background: #a31818; }
            QPushButton#primaryAction:focus { border: 2px solid white; padding: 3px 11px; }
            QTableWidget { selection-background-color: #8c0101; selection-color: white; }
            QTableWidget#clubCatalog { selection-background-color: #54282b; }
        """)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(16)
        toolbar = QHBoxLayout()
        brand = QLabel("Wittvolved")
        brand.setObjectName("wittvolvedBrand")
        toolbar.addWidget(brand)
        toolbar.addStretch()
        label = QLabel("Demo identity")
        self.identity = QComboBox()
        label.setBuddy(self.identity)
        toolbar.addWidget(label)
        toolbar.addWidget(self.identity)
        layout.addLayout(toolbar)
        columns = QHBoxLayout()
        columns.setSpacing(24)
        layout.addLayout(columns, 1)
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
        self.search_button.setObjectName("primaryAction")
        search_row.addWidget(self.query)
        search_row.addWidget(self.search_button)
        catalog_column.addLayout(search_row)

        self.feedback = QLabel()
        self.feedback.setWordWrap(True)
        catalog_column.addWidget(self.feedback)
        self.catalog = self._table(["Club", "Tags"])
        self.catalog.setObjectName("clubCatalog")
        self._catalog_resize_timer = QTimer(self)
        self._catalog_resize_timer.setSingleShot(True)
        self._catalog_resize_timer.timeout.connect(self._size_catalog_rows)
        self.catalog.horizontalHeader().sectionResized.connect(self._schedule_catalog_rows)
        catalog_column.addWidget(self.catalog, 1)

        self.detail_title = QLabel()
        self.detail_title.setTextFormat(Qt.TextFormat.PlainText)
        self.detail_title.setWordWrap(True)
        self.detail_title.setContentsMargins(0, 0, 0, 5)
        details_column.addWidget(self.detail_title)

        self.detail_panel = QWidget()
        detail_layout = QVBoxLayout(self.detail_panel)
        detail_layout.setContentsMargins(0, 0, 0, 0)
        profile = QFormLayout()
        profile.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        profile.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)
        profile.setFormAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        self.description = self._profile_field(profile, "Description", ProfileDescription())
        self.tags = TagChips(reserve_wrapped_height=True)
        profile.addRow("Tags", self.tags)
        self.activity = self._profile_field(profile, "Activity status")
        self.contact = self._profile_field(profile, "Contact")
        detail_layout.addLayout(profile)
        self.leader_actions = QWidget()
        actions = QHBoxLayout(self.leader_actions)
        actions.setContentsMargins(0, 6, 0, 6)
        self.edit_profile = QPushButton("Edit profile")
        self.add_event = QPushButton("Add event")
        self.add_event.setObjectName("primaryAction")
        self.edit_event = QPushButton("Edit selected event")
        actions.addWidget(self.edit_profile)
        actions.addStretch()
        actions.addWidget(self.add_event)
        actions.addWidget(self.edit_event)
        detail_layout.addWidget(self.leader_actions)
        self.event_heading = QLabel("<b>Upcoming events</b>")
        detail_layout.addWidget(self.event_heading)
        self.event_feedback = QLabel("No upcoming events.")
        detail_layout.addWidget(self.event_feedback)
        self.events = self._table(["Date", "Time", "Event", "Location"])
        for column in (0, 1):
            self.events.horizontalHeader().setSectionResizeMode(
                column, QHeaderView.ResizeMode.ResizeToContents
            )
        detail_layout.addWidget(self.events, 1)
        self.detail_scroll = QScrollArea()
        self.detail_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.detail_scroll.setWidgetResizable(True)
        self.detail_scroll.setWidget(self.detail_panel)
        details_column.addWidget(self.detail_scroll, 1)
        details_column.addStretch()

        self.search_button.clicked.connect(self._search)
        self.query.returnPressed.connect(self._search)
        self.catalog.itemSelectionChanged.connect(self._open_selected_club)
        self.events.itemSelectionChanged.connect(self._update_event_action)
        self.edit_profile.clicked.connect(self._edit_profile)
        self.add_event.clicked.connect(self._add_event)
        self.edit_event.clicked.connect(self._edit_event)
        try:
            for identity in self.service.list_identities():
                self.identity.addItem(
                    f"{identity.display_name} · {identity.role.title()}", identity.identity_id
                )
        except StorageError:
            self.statusBar().showMessage("Could not load the demo identities.")
        self.identity.currentIndexChanged.connect(self._change_identity)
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
    def _profile_field(form: QFormLayout, name: str, field: QLabel | None = None) -> QLabel:
        if field is None:
            field = QLabel()
        field.setTextFormat(Qt.TextFormat.PlainText)
        field.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        field.setWordWrap(True)
        form.addRow(name, field)
        return field

    def _clear_detail(self, message: str = "Select a club to view its profile."):
        self.detail = None
        self.visible_events = ()
        self._set_detail_title(message, club_selected=False)
        self.detail_scroll.hide()

    def _set_detail_title(self, text: str, *, club_selected: bool):
        font = self.font()
        font.setBold(True)
        font.setPointSize(26 if club_selected else 15)
        self.detail_title.setFont(font)
        self.detail_title.setText(text)

    def _size_catalog_rows(self):
        width = self.catalog.columnWidth(1) - 2
        for row in range(self.catalog.rowCount()):
            tags = self.catalog.cellWidget(row, 1)
            if tags is not None:
                self.catalog.setRowHeight(row, max(40, tags.heightForWidth(width) + 4))

    def _schedule_catalog_rows(self):
        # Measure after Qt has applied the stretched column widths and widget fonts.
        self._catalog_resize_timer.start(0)

    def _search(self):
        self._reload_catalog()

    def _reload_catalog(self, keep_club: int | None = None):
        self._clear_detail()
        self.feedback.clear()
        self.feedback.hide()
        with QSignalBlocker(self.catalog):
            self.catalog.clearSelection()
            self.catalog.setRowCount(0)
            try:
                clubs = self.service.search_clubs(self.query.text())
            except StorageError:
                self.feedback.setText("Could not load the club catalog.")
                self.feedback.show()
                return
            self.catalog.setRowCount(len(clubs))
            for row, club in enumerate(clubs):
                name = QTableWidgetItem(club.name)
                font = self.catalog.font()
                font.setPointSize(16)
                font.setBold(True)
                name.setFont(font)
                name.setToolTip(club.name)
                name.setData(Qt.ItemDataRole.UserRole, club.club_id)
                self.catalog.setItem(row, 0, name)
                tags_item = QTableWidgetItem()
                tags_item.setData(Qt.ItemDataRole.AccessibleTextRole, ", ".join(club.tags))
                tags_item.setToolTip("\n".join(club.tags))
                self.catalog.setItem(row, 1, tags_item)
                tags = TagChips(club.tags)
                tags.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
                self.catalog.setCellWidget(row, 1, tags)
        self._schedule_catalog_rows()
        if not clubs:
            self.feedback.setText("No clubs match your search.")
            self.feedback.show()
            self._clear_detail("Try another club name or tag.")
        for row, club in enumerate(clubs):
            if club.club_id == keep_club:
                self.catalog.selectRow(row)
                break

    def _change_identity(self):
        self.statusBar().clearMessage()
        self._open_selected_club()

    def _open_selected_club(self):
        selected = self.catalog.selectionModel().selectedRows()
        if not selected:
            self._clear_detail()
            return
        club_id = selected[0].data(Qt.ItemDataRole.UserRole)
        try:
            details = self.service.get_club(club_id)
            actor_id = self.identity.currentData()
            can_edit = actor_id is not None and self.service.can_edit_club(actor_id, club_id)
            events = (
                self.service.events_for_edit(actor_id, club_id)
                if can_edit else details.upcoming_events
            )
        except NotFound:
            self._clear_detail("That club is no longer available. Search again.")
        except AccessDenied:
            # An assignment can change between the advisory check and the scoped read.
            self._show_detail(details, details.upcoming_events, can_edit=False)
        except StorageError:
            self._clear_detail("Could not load this club.")
        else:
            self._show_detail(details, events, can_edit=can_edit)

    def _show_detail(self, details: ClubDetail, events: tuple[Event, ...], *, can_edit: bool):
        self.detail = details
        self.visible_events = events
        profile = details.profile
        self._set_detail_title(profile.name, club_selected=True)
        self.description.setText(profile.description)
        self.tags.set_tags(profile.tags)
        self.activity.setText(profile.activity_status)
        self.contact.setText(profile.contact_info)

        self.leader_actions.setVisible(can_edit)
        self.event_heading.setText("<b>Club events</b>" if can_edit else "<b>Upcoming events</b>")
        self.event_feedback.setText("No events." if can_edit else "No upcoming events.")
        with QSignalBlocker(self.events):
            self.events.clearSelection()
            self.events.setRowCount(len(events))
            for row, event in enumerate(events):
                values = (
                    event.starts_local.date().isoformat(),
                    event.starts_local.strftime("%H:%M"),
                    event.title,
                    event.location,
                )
                for column, value in enumerate(values):
                    cell = QTableWidgetItem(value)
                    cell.setData(Qt.ItemDataRole.UserRole, event.event_id)
                    self.events.setItem(row, column, cell)
        self.events.setVisible(bool(events))
        self.event_feedback.setVisible(not events)
        self.detail_scroll.verticalScrollBar().setValue(0)
        self.detail_scroll.show()
        self._update_event_action()

    def _update_event_action(self):
        self.edit_event.setEnabled(bool(self.events.selectionModel().selectedRows()))

    def _edit_profile(self):
        if self.detail is None or self.leader_actions.isHidden():
            return
        actor_id, profile = self.identity.currentData(), self.detail.profile
        dialog = ProfileDialog(
            self, profile, lambda changes: self.service.update_profile(actor_id, profile.club_id, changes)
        )
        result = dialog.exec()
        dialog.deleteLater()
        if result == QDialog.DialogCode.Accepted:
            self._reload_catalog(keep_club=profile.club_id)
            self.statusBar().showMessage("Club profile saved.", 5000)

    def _add_event(self):
        self._open_event_editor()

    def _edit_event(self):
        selected = self.events.selectionModel().selectedRows()
        if selected:
            event_id = selected[0].data(Qt.ItemDataRole.UserRole)
            event = next((item for item in self.visible_events if item.event_id == event_id), None)
            if event is not None:
                self._open_event_editor(event)

    def _open_event_editor(self, event: Event | None = None):
        if self.detail is None or self.leader_actions.isHidden():
            return
        actor_id, club_id = self.identity.currentData(), self.detail.profile.club_id

        def save(fields: EventFields):
            if event is None:
                self.service.create_event(actor_id, club_id, fields)
            else:
                self.service.update_event(actor_id, event.event_id, fields)

        dialog = EventDialog(self, save, event)
        result = dialog.exec()
        dialog.deleteLater()
        if result == QDialog.DialogCode.Accepted:
            self._open_selected_club()
            self.statusBar().showMessage("Event saved.", 5000)
