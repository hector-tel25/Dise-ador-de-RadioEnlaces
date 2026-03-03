"""
config.py
─────────
Paleta de colores y stylesheet global de la aplicación.
Para cambiar el tema basta con editar este archivo.
"""

# ── Paleta de colores ──────────────────────────────────────────
C = dict(
    bg      = "#0d1117",
    panel   = "#161b22",
    panel2  = "#21262d",
    border  = "#30363d",
    accent  = "#58a6ff",
    green   = "#3fb950",
    orange  = "#f0883e",
    yellow  = "#e3b341",
    red     = "#ff7b72",
    purple  = "#d2a8ff",
    muted   = "#8b949e",
    text    = "#c9d1d9",
    white   = "#f0f6fc",
    teal    = "#39d0d8",
)

# ── Qt Style Sheet global ──────────────────────────────────────
DARK_QSS = f"""
QWidget {{
    background-color: {C['bg']};
    color: {C['text']};
    font-family: 'Segoe UI', 'Ubuntu', sans-serif;
    font-size: 9pt;
}}
QMainWindow {{
    background-color: {C['bg']};
}}
QGroupBox {{
    background-color: {C['panel']};
    border: 1px solid {C['border']};
    border-radius: 6px;
    margin-top: 8px;
    padding: 6px 8px 8px 8px;
    font-weight: bold;
    color: {C['white']};
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 6px;
    color: {C['accent']};
    font-size: 9pt;
}}
QLineEdit {{
    background-color: #1c2128;
    border: 1px solid {C['border']};
    border-radius: 4px;
    padding: 4px 8px;
    color: {C['white']};
    font-family: 'Consolas', 'Courier New', monospace;
    font-size: 9pt;
}}
QLineEdit:focus {{
    border: 1px solid {C['accent']};
}}
QTextEdit {{
    background-color: #1c2128;
    border: 1px solid {C['border']};
    border-radius: 4px;
    padding: 4px;
    color: {C['white']};
    font-family: 'Consolas', 'Courier New', monospace;
    font-size: 9pt;
}}
QTextEdit:focus {{
    border: 1px solid {C['accent']};
}}
QPushButton#btnCalc {{
    background-color: {C['accent']};
    color: #0d1117;
    border: none;
    border-radius: 6px;
    padding: 10px 18px;
    font-weight: bold;
    font-size: 10pt;
}}
QPushButton#btnCalc:hover   {{ background-color: #79b8ff; }}
QPushButton#btnCalc:pressed {{ background-color: #1f6feb; }}
QPushButton#btnClear {{
    background-color: {C['panel2']};
    color: {C['muted']};
    border: 1px solid {C['border']};
    border-radius: 6px;
    padding: 6px 14px;
    font-size: 9pt;
}}
QPushButton#btnClear:hover {{ color: {C['text']}; border-color: {C['muted']}; }}
QTabWidget::pane {{
    border: 1px solid {C['border']};
    border-radius: 6px;
    background: {C['panel']};
}}
QTabBar::tab {{
    background: {C['panel2']};
    color: {C['muted']};
    padding: 8px 18px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    margin-right: 2px;
    font-size: 9pt;
}}
QTabBar::tab:selected {{
    background: {C['panel']};
    color: {C['accent']};
    border-bottom: 2px solid {C['accent']};
}}
QTabBar::tab:hover {{ color: {C['text']}; }}
QTableWidget {{
    background-color: {C['panel']};
    gridline-color: {C['border']};
    border: none;
    font-family: 'Consolas', monospace;
    font-size: 8.5pt;
}}
QTableWidget::item {{ padding: 3px 8px; }}
QTableWidget::item:selected {{
    background-color: #1f6feb;
    color: {C['white']};
}}
QHeaderView::section {{
    background-color: {C['panel2']};
    color: {C['accent']};
    padding: 5px 8px;
    border: none;
    border-right: 1px solid {C['border']};
    font-weight: bold;
    font-size: 8.5pt;
}}
QScrollArea {{ border: none; }}
QScrollBar:vertical {{
    background: {C['bg']};
    width: 8px;
    border-radius: 4px;
}}
QScrollBar::handle:vertical {{
    background: {C['border']};
    border-radius: 4px;
    min-height: 30px;
}}
QScrollBar::handle:vertical:hover {{ background: {C['muted']}; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QStatusBar {{
    background: {C['panel2']};
    color: {C['muted']};
    font-size: 8.5pt;
    border-top: 1px solid {C['border']};
}}
QLabel#lblTitle {{
    font-size: 14pt;
    font-weight: bold;
    color: {C['white']};
}}
QLabel#lblSub {{
    font-size: 9pt;
    color: {C['muted']};
}}
QLabel#lblResult {{
    font-family: 'Consolas', monospace;
    font-size: 10pt;
    font-weight: bold;
    color: {C['accent']};
}}
QLabel#lblOK   {{ color: {C['green']};  font-weight: bold; }}
QLabel#lblFAIL {{ color: {C['red']};    font-weight: bold; }}
QFrame#divider {{
    background-color: {C['border']};
    max-height: 1px;
}}
"""
