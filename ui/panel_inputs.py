"""
ui/panel_inputs.py
──────────────────
Panel izquierdo desplazable con:
  - Parámetros RF (frecuencia, k, Q, σ, b)
  - Antenas y equipos (alturas, potencia, sensibilidad, cables)
  - Tabla editable del perfil topográfico (+ / - / ordenar)
  - Título del gráfico
  - Botones Calcular y Limpiar

Expone:
  - inp          : dict[str, QLineEdit]  con todos los campos
  - tbl_perfil   : QTableWidget         de la topografía
  - lbl_npoints  : QLabel               con el contador de puntos
  - sig_calcular : señal emitida al presionar Calcular
  - sig_limpiar  : señal emitida al presionar Limpiar
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QLineEdit, QPushButton, QScrollArea,
    QFrame, QTableWidget, QTableWidgetItem, QHeaderView,
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui  import QColor

from config import C


# ── Helpers de construcción ────────────────────────────────────

def _section_title(text: str, parent_layout: QVBoxLayout) -> None:
    """Título de sección con línea separadora."""
    lbl = QLabel(text)
    lbl.setStyleSheet(
        f"color:{C['accent']}; font-size:9pt; font-weight:bold;"
        f"background:transparent; padding:4px 0 2px 0; letter-spacing:1px;"
    )
    parent_layout.addWidget(lbl)
    line = QFrame()
    line.setFrameShape(QFrame.Shape.HLine)
    line.setStyleSheet(f"background:{C['border']}; max-height:1px; border:none;")
    parent_layout.addWidget(line)


def _param_widget(key: str, label: str, default: str,
                  unit: str, tip: str,
                  inp_dict: dict) -> QWidget:
    """
    Crea y retorna un widget de parámetro con:
      label arriba  +  ⓘ tooltip  +  QLineEdit grande abajo.
    Registra el QLineEdit en inp_dict[key].
    """
    w = QWidget()
    w.setStyleSheet(f"background:{C['panel2']}; border-radius:6px;")
    wl = QVBoxLayout(w)
    wl.setContentsMargins(10, 7, 10, 7)
    wl.setSpacing(2)

    # Fila header: label | unidad | stretch | ⓘ
    header = QWidget()
    header.setStyleSheet("background:transparent;")
    hl = QHBoxLayout(header)
    hl.setContentsMargins(0, 0, 0, 0)

    lbl = QLabel(label)
    lbl.setStyleSheet(f"color:{C['muted']}; font-size:8pt; background:transparent;")
    hl.addWidget(lbl)

    if unit:
        u = QLabel(unit)
        u.setStyleSheet(
            f"color:{C['accent']}; font-size:8pt; font-weight:bold; background:transparent;")
        hl.addWidget(u)

    hl.addStretch()

    tip_lbl = QLabel("ⓘ")
    tip_lbl.setToolTip(tip)
    tip_lbl.setStyleSheet(f"color:{C['muted']}; font-size:7pt; background:transparent;")
    hl.addWidget(tip_lbl)
    wl.addWidget(header)

    inp = QLineEdit(default)
    inp.setStyleSheet(
        f"background:#0d1117; color:{C['white']}; font-size:11pt; font-weight:bold;"
        f"font-family:'Consolas',monospace; border:1px solid {C['border']};"
        f"border-radius:4px; padding:4px 6px;"
    )
    inp.setToolTip(tip)
    wl.addWidget(inp)
    inp_dict[key] = inp
    return w


def _mini_btn(text: str, tooltip: str, color: str = C['muted']) -> QPushButton:
    b = QPushButton(text)
    b.setToolTip(tooltip)
    b.setFixedHeight(26)
    b.setStyleSheet(
        f"QPushButton {{ background:{C['panel']}; color:{color};"
        f"border:1px solid {C['border']}; border-radius:5px;"
        f"font-size:9pt; padding:0 10px; }}"
        f"QPushButton:hover {{ border-color:{color}; color:{C['white']}; }}"
    )
    return b


# ══════════════════════════════════════════════════════════════
class InputPanel(QScrollArea):
    """
    Panel izquierdo completo (QScrollArea).

    Señales
    -------
    sig_calcular  emitida al presionar ⚡ CALCULAR
    sig_limpiar   emitida al presionar 🗑 Limpiar
    """

    sig_calcular = pyqtSignal()
    sig_limpiar  = pyqtSignal()

    # Datos de ejemplo precargados
    EJEMPLO = [
        (0, 125), (5, 85), (10, 75), (15, 80), (20, 66),
        (25, 40), (30, 60), (35, 73), (40, 75), (45, 95),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setFixedWidth(340)
        self.setStyleSheet(
            f"background:{C['panel']}; border:none;"
            f"border-right:1px solid {C['border']};"
        )

        self.inp: dict[str, QLineEdit] = {}

        inner = QWidget()
        inner.setStyleSheet(f"background:{C['panel']};")
        layout = QVBoxLayout(inner)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(12)

        self._build_rf(layout)
        self._build_antenas(layout)
        self._build_perfil(layout)
        self._build_titulo(layout)
        self._build_botones(layout)

        layout.addStretch()
        self.setWidget(inner)
        self.load_example()

    # ── Sección RF ─────────────────────────────────────────────
    def _build_rf(self, layout: QVBoxLayout) -> None:
        _section_title("⚙   PARÁMETROS RF", layout)

        params = [
            ("freq",  "Frecuencia",    "3.5",  "GHz", "Frecuencia de trabajo del enlace"),
            ("k",     "Factor k",      "1.333","",    "Factor de refracción atmosférica\nk=4/3 para condiciones estándar"),
            ("Q",     "Confiabilidad", "0.999","",    "Disponibilidad requerida del enlace\n0.999 = 99.9%"),
            ("sigma", "σ terreno",     "1",    "",    "Factor de rugosidad del terreno\n1=intermedias, 0.5=llano, 4=montañoso"),
            ("b",     "b clima",       "0.25", "",    "Factor climático\n0.25=mediterráneo, 0.5=húmedo, 0.125=seco"),
        ]

        grid_w = QWidget()
        grid_w.setStyleSheet("background:transparent;")
        grid = QGridLayout(grid_w)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(8)

        for i, (key, label, default, unit, tip) in enumerate(params):
            grid.addWidget(
                _param_widget(key, label, default, unit, tip, self.inp),
                i // 2, i % 2,
            )
        layout.addWidget(grid_w)

    # ── Sección Antenas ────────────────────────────────────────
    def _build_antenas(self, layout: QVBoxLayout) -> None:
        _section_title("📡   ANTENAS Y EQUIPOS", layout)

        params = [
            ("h_a",    "Altura ant. Sitio A", "10",  "m",   "Altura de antena en Sitio A sobre el terreno"),
            ("h_b",    "Altura ant. Sitio B", "10",  "m",   "Altura de antena en Sitio B sobre el terreno"),
            ("ptx",    "Potencia TX",         "27",  "dBm", "Potencia del transmisor"),
            ("sens",   "Sensibilidad RX",     "-85", "dBm", "Mínima señal aceptable en el receptor"),
            ("cables", "Pérd. cables",        "2",   "dB",  "Pérdidas totales por cables y conectores"),
        ]

        grid_w = QWidget()
        grid_w.setStyleSheet("background:transparent;")
        grid = QGridLayout(grid_w)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(8)

        for i, (key, label, default, unit, tip) in enumerate(params):
            grid.addWidget(
                _param_widget(key, label, default, unit, tip, self.inp),
                i // 2, i % 2,
            )
        layout.addWidget(grid_w)

    # ── Sección Perfil Topográfico ─────────────────────────────
    def _build_perfil(self, layout: QVBoxLayout) -> None:
        _section_title("🗺   PERFIL TOPOGRÁFICO", layout)

        container = QWidget()
        container.setStyleSheet(f"background:{C['panel2']}; border-radius:8px;")
        cl = QVBoxLayout(container)
        cl.setContentsMargins(10, 10, 10, 10)
        cl.setSpacing(8)

        # Barra superior: contador + botones
        top = QWidget()
        top.setStyleSheet("background:transparent;")
        tl = QHBoxLayout(top)
        tl.setContentsMargins(0, 0, 0, 0)
        tl.setSpacing(6)

        self.lbl_npoints = QLabel("0 puntos")
        self.lbl_npoints.setStyleSheet(
            f"color:{C['red']}; font-size:8.5pt; font-weight:bold;"
            f"background:{C['panel']}; border-radius:10px; padding:2px 10px;"
        )
        tl.addWidget(self.lbl_npoints)
        tl.addStretch()

        btn_add  = _mini_btn("＋ Fila",    "Agregar fila al final",          C['green'])
        btn_del  = _mini_btn("－ Fila",    "Eliminar fila seleccionada",      C['red'])
        btn_sort = _mini_btn("↕ Ordenar", "Ordenar puntos por distancia",    C['accent'])
        tl.addWidget(btn_add)
        tl.addWidget(btn_del)
        tl.addWidget(btn_sort)
        cl.addWidget(top)

        # Tabla editable
        self.tbl_perfil = QTableWidget(0, 2)
        self.tbl_perfil.setHorizontalHeaderLabels(["Distancia (km)", "Altura (m)"])
        self.tbl_perfil.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch)
        self.tbl_perfil.verticalHeader().setDefaultSectionSize(30)
        self.tbl_perfil.verticalHeader().setVisible(True)
        self.tbl_perfil.setMinimumHeight(240)
        self.tbl_perfil.setMaximumHeight(320)
        self.tbl_perfil.setStyleSheet(
            f"QTableWidget {{"
            f"  background:#0d1117; gridline-color:{C['border']};"
            f"  border:1px solid {C['border']}; border-radius:6px;"
            f"  font-family:'Consolas',monospace; font-size:10.5pt;"
            f"  font-weight:bold; color:{C['white']};"
            f"}}"
            f"QTableWidget::item {{ padding:2px 8px; }}"
            f"QTableWidget::item:selected {{ background:#1f6feb; color:#ffffff; }}"
            f"QTableWidget::item:focus {{"
            f"  background:#1c2f50; border:1px solid {C['accent']}; }}"
            f"QHeaderView::section {{"
            f"  background:{C['panel2']}; color:{C['accent']};"
            f"  font-weight:bold; font-size:8.5pt; padding:5px; border:none;"
            f"  border-bottom:2px solid {C['accent']}; }}"
            f"QTableCornerButton::section {{ background:{C['panel2']}; }}"
        )
        self.tbl_perfil.verticalHeader().setStyleSheet(
            f"QHeaderView::section {{"
            f"  background:{C['panel2']}; color:{C['muted']};"
            f"  font-size:7.5pt; border:none;"
            f"  border-bottom:1px solid {C['border']}; padding:0 4px; }}"
        )
        self.tbl_perfil.itemChanged.connect(self._validar_celda)
        self.tbl_perfil.model().rowsInserted.connect(self._update_point_count)
        self.tbl_perfil.model().rowsRemoved.connect(self._update_point_count)
        cl.addWidget(self.tbl_perfil)

        btn_add.clicked.connect(self._add_row)
        btn_del.clicked.connect(self._del_row)
        btn_sort.clicked.connect(self._sort_rows)

        layout.addWidget(container)

    # ── Título del gráfico ─────────────────────────────────────
    def _build_titulo(self, layout: QVBoxLayout) -> None:
        _section_title("🏷   TÍTULO DEL GRÁFICO", layout)

        w = QWidget()
        w.setStyleSheet(f"background:{C['panel2']}; border-radius:6px;")
        wl = QVBoxLayout(w)
        wl.setContentsMargins(10, 7, 10, 7)
        wl.setSpacing(3)

        hint = QLabel("Nombre del gráfico")
        hint.setStyleSheet(f"color:{C['muted']}; font-size:8pt; background:transparent;")
        wl.addWidget(hint)

        inp = QLineEdit("Radioenlace SRI")
        inp.setStyleSheet(
            f"background:#0d1117; color:{C['white']}; font-size:10pt; font-weight:bold;"
            f"font-family:'Consolas',monospace; border:1px solid {C['border']};"
            f"border-radius:4px; padding:5px 8px;"
        )
        wl.addWidget(inp)
        self.inp["titulo"] = inp
        layout.addWidget(w)

    # ── Botones ────────────────────────────────────────────────
    def _build_botones(self, layout: QVBoxLayout) -> None:
        layout.addSpacing(4)

        btn_calc = QPushButton("⚡   CALCULAR Y GRAFICAR")
        btn_calc.setObjectName("btnCalc")
        btn_calc.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_calc.setMinimumHeight(46)
        btn_calc.setStyleSheet(
            f"QPushButton {{ background:qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 #1f6feb,stop:1 {C['accent']});"
            f"color:#fff; border:none; border-radius:8px;"
            f"font-size:11pt; font-weight:bold; letter-spacing:1px; }}"
            f"QPushButton:hover {{ background:qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 #388bfd,stop:1 #79b8ff); }}"
            f"QPushButton:pressed {{ background:#1f4f8a; }}"
        )
        btn_calc.clicked.connect(self.sig_calcular.emit)

        btn_clear = QPushButton("🗑   Limpiar resultados")
        btn_clear.setObjectName("btnClear")
        btn_clear.setMinimumHeight(34)
        btn_clear.setStyleSheet(
            f"QPushButton {{ background:transparent; color:{C['muted']};"
            f"border:1px solid {C['border']}; border-radius:6px; font-size:9pt; }}"
            f"QPushButton:hover {{ color:{C['white']}; border-color:{C['muted']}; }}"
        )
        btn_clear.clicked.connect(self.sig_limpiar.emit)

        layout.addWidget(btn_calc)
        layout.addWidget(btn_clear)

    # ── API pública: leer perfil ───────────────────────────────
    def get_perfil(self) -> tuple[list[float], list[float]]:
        """
        Lee la tabla topográfica y devuelve (distancias, alturas).
        Lanza ValueError si hay datos inválidos o menos de 3 puntos.
        """
        dist, alt = [], []
        for row in range(self.tbl_perfil.rowCount()):
            d_item = self.tbl_perfil.item(row, 0)
            h_item = self.tbl_perfil.item(row, 1)
            if not d_item or not h_item:
                continue
            d_txt = (d_item.text() or "").strip().replace(",", ".")
            h_txt = (h_item.text() or "").strip().replace(",", ".")
            if not d_txt or not h_txt:
                continue
            try:
                dist.append(float(d_txt))
                alt.append(float(h_txt))
            except ValueError:
                raise ValueError(
                    f"Fila {row+1}: valores no numéricos ({d_txt!r}, {h_txt!r})")
        if len(dist) < 3:
            raise ValueError("Se necesitan al menos 3 puntos en el perfil.")
        return dist, alt

    def get_params(self) -> dict:
        """Devuelve todos los parámetros numéricos como dict."""
        return {k: float(v.text().replace(",", "."))
                for k, v in self.inp.items() if k != "titulo"}

    def get_titulo(self) -> str:
        return self.inp["titulo"].text() or "Radioenlace"

    # ── Tabla: operaciones ─────────────────────────────────────
    def _add_row(self) -> None:
        row = self.tbl_perfil.rowCount()
        self.tbl_perfil.insertRow(row)
        for col in range(2):
            item = QTableWidgetItem("")
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.tbl_perfil.setItem(row, col, item)
        self.tbl_perfil.scrollToBottom()
        self.tbl_perfil.setCurrentCell(row, 0)
        self.tbl_perfil.editItem(self.tbl_perfil.item(row, 0))

    def _del_row(self) -> None:
        rows = sorted(
            {i.row() for i in self.tbl_perfil.selectedItems()}, reverse=True)
        if not rows:
            last = self.tbl_perfil.rowCount() - 1
            if last >= 0:
                rows = [last]
        for r in rows:
            self.tbl_perfil.removeRow(r)

    def _sort_rows(self) -> None:
        self.tbl_perfil.sortItems(0, Qt.SortOrder.AscendingOrder)

    def _update_point_count(self) -> None:
        n = self.tbl_perfil.rowCount()
        color = C['green'] if n >= 3 else C['red']
        self.lbl_npoints.setText(f"{n} punto{'s' if n != 1 else ''}")
        self.lbl_npoints.setStyleSheet(
            f"color:{color}; font-size:8.5pt; font-weight:bold;"
            f"background:{C['panel']}; border-radius:10px; padding:2px 10px;"
        )

    def _validar_celda(self, item: QTableWidgetItem) -> None:
        """Resalta fondo rojo si el valor no es numérico."""
        try:
            float(item.text().replace(",", "."))
            item.setForeground(QColor(C['white']))
            item.setBackground(QColor("#0d1117"))
        except ValueError:
            if item.text().strip():
                item.setForeground(QColor(C['white']))
                item.setBackground(QColor("#3d0808"))

    def _set_row(self, row: int, dist: float, alt: float) -> None:
        for col, val in enumerate([dist, alt]):
            item = QTableWidgetItem(str(val))
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.tbl_perfil.setItem(row, col, item)

    # ── Ejemplo predefinido ────────────────────────────────────
    def load_example(self) -> None:
        self.tbl_perfil.blockSignals(True)
        self.tbl_perfil.setRowCount(len(self.EJEMPLO))
        for row, (d, h) in enumerate(self.EJEMPLO):
            self._set_row(row, d, h)
        self.tbl_perfil.blockSignals(False)
        self._update_point_count()
