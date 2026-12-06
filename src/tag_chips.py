from PySide6.QtCore import QRect, QSize, Qt
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import QSizePolicy, QWidget


class TagChips(QWidget):
    """Show each tag as a crimson chip, wrapping at the available width."""

    def __init__(
        self, tags: tuple[str, ...] = (), *, reserve_wrapped_height: bool = False
    ):
        super().__init__()
        self._reserve_wrapped_height = reserve_wrapped_height
        policy = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        policy.setHeightForWidth(True)
        self.setSizePolicy(policy)
        self.set_tags(tags)

    def set_tags(self, tags: tuple[str, ...]) -> None:
        self.tags = tags
        self.setAccessibleName(", ".join(tags) or "No tags")
        self.setToolTip("\n".join(tags))
        self._fit_wrapped_height()
        self.updateGeometry()
        self.update()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if event.size().width() != event.oldSize().width():
            self._fit_wrapped_height()

    def _fit_wrapped_height(self) -> None:
        if self._reserve_wrapped_height:
            # A form can allocate the preferred one-line height even when chips wrap.
            self.setMinimumHeight(self.heightForWidth(self.width()))

    def _positions(self, width: int) -> list[tuple[QRect, str]]:
        metrics = self.fontMetrics()
        chip_height = metrics.height() + 6
        max_width = max(width - 8, 1)
        x, y = 4, 3
        positions = []
        for tag in self.tags:
            natural_width = metrics.horizontalAdvance(tag) + 20
            chip_width = min(natural_width, max_width)
            if x > 4 and x + chip_width > width - 4:
                x, y = 4, y + chip_height + 4
            label = tag
            if chip_width < natural_width:
                label = metrics.elidedText(
                    tag, Qt.TextElideMode.ElideRight, max(chip_width - 16, 0)
                )
            positions.append((QRect(x, y, chip_width, chip_height), label))
            x += chip_width + 5
        return positions

    def heightForWidth(self, width: int) -> int:
        positions = self._positions(width)
        return positions[-1][0].bottom() + 4 if positions else self.fontMetrics().height() + 6

    def sizeHint(self) -> QSize:
        return QSize(200, self.heightForWidth(200))

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.translate(0, max((self.height() - self.heightForWidth(self.width())) // 2, 0))
        for rect, label in self._positions(self.width()):
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor("#8c0101"))
            painter.drawRoundedRect(rect, 6, 6)
            painter.setPen(QColor("white"))
            painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, label)
