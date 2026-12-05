from datetime import datetime
from pathlib import Path
import sys

from PySide6.QtCore import QStandardPaths
from PySide6.QtWidgets import QApplication, QMessageBox

from .domain import StorageError
from .repository import SQLiteRepository
from .service import WittvolvedService
from .window import DiscoveryWindow


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("Wittvolved")
    data = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppDataLocation)
    if not data:
        QMessageBox.critical(None, "Wittvolved", "Could not find the local data directory.")
        return 1

    repository = SQLiteRepository(Path(data) / "wittvolved.db")
    try:
        repository.initialize(datetime.now())
    except StorageError as error:
        QMessageBox.critical(None, "Wittvolved", str(error))
        return 1

    window = DiscoveryWindow(WittvolvedService(repository))
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
