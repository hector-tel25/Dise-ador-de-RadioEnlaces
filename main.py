"""
main.py
───────
Punto de entrada de la aplicación.

Uso:
    python main.py
"""

import sys

import matplotlib
matplotlib.use("QtAgg")

from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui     import QPalette, QColor

from config          import C
from ui.main_window  import MainWindow


def _apply_dark_palette(app: QApplication) -> None:
    """Paleta base oscura para el estilo Fusion."""
    palette = QPalette()
    roles = {
        QPalette.ColorRole.Window:          C['bg'],
        QPalette.ColorRole.WindowText:      C['text'],
        QPalette.ColorRole.Base:            C['panel'],
        QPalette.ColorRole.AlternateBase:   C['panel2'],
        QPalette.ColorRole.ToolTipBase:     C['panel2'],
        QPalette.ColorRole.ToolTipText:     C['text'],
        QPalette.ColorRole.Text:            C['text'],
        QPalette.ColorRole.Button:          C['panel2'],
        QPalette.ColorRole.ButtonText:      C['text'],
        QPalette.ColorRole.BrightText:      C['white'],
        QPalette.ColorRole.Highlight:       C['accent'],
        QPalette.ColorRole.HighlightedText: C['bg'],
    }
    for role, color in roles.items():
        palette.setColor(role, QColor(color))
    app.setPalette(palette)


def main() -> None:
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    _apply_dark_palette(app)

    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
