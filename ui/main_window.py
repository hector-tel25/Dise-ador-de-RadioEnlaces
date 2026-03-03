"""
ui/main_window.py
─────────────────
Ventana principal de la aplicación.

Orquesta:
  - InputPanel     (panel izquierdo)
  - ProfileCanvas  (gráfico interactivo)
  - Tabla de resultados (QTableWidget de solo lectura)
  - Tab de balance del enlace
"""

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QFrame, QSplitter, QTabWidget,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QStatusBar, QMessageBox,
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui  import QColor, QPalette

from matplotlib.backends.backend_qtagg import NavigationToolbar2QT

from config           import C, DARK_QSS
from core.calculos    import calcular_enlace
from ui.canvas        import ProfileCanvas
from ui.panel_inputs  import InputPanel


def _h_line() -> QFrame:
    f = QFrame()
    f.setObjectName("divider")
    f.setFrameShape(QFrame.Shape.HLine)
    f.setFixedHeight(1)
    return f


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Diseñador de Radioenlace · SRI")
        self.resize(1400, 860)
        self.setStyleSheet(DARK_QSS)
        self._build_ui()

    # ── Construcción UI ────────────────────────────────────────
    def _build_ui(self) -> None:
        root = QWidget()
        self.setCentralWidget(root)
        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        root_layout.addWidget(self._build_titlebar())

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setHandleWidth(3)
        splitter.setStyleSheet(f"QSplitter::handle {{ background:{C['border']}; }}")
        root_layout.addWidget(splitter)

        # Panel izquierdo
        self.panel = InputPanel()
        self.panel.sig_calcular.connect(self._calcular)
        self.panel.sig_limpiar.connect(self._limpiar)
        splitter.addWidget(self.panel)

        # Panel derecho (tabs)
        right = QWidget()
        rl = QVBoxLayout(right)
        rl.setContentsMargins(6, 6, 6, 0)
        rl.setSpacing(0)

        self.tabs = QTabWidget()
        rl.addWidget(self.tabs)

        self.canvas = ProfileCanvas()
        self.tabs.addTab(self._build_tab_grafico(), "  📊 Gráfico del Perfil  ")
        self.tabs.addTab(self._build_tab_tabla(),   "  📋 Tabla de Resultados  ")
        self.tabs.addTab(self._build_tab_balance(), "  🔢 Balance del Enlace  ")

        splitter.addWidget(right)
        splitter.setSizes([340, 1060])

        self.status = QStatusBar()
        self.setStatusBar(self.status)
        self.status.showMessage("Listo.  Cargá los datos y presioná CALCULAR.")

    def _build_titlebar(self) -> QWidget:
        bar = QWidget()
        bar.setStyleSheet(
            f"background:{C['panel']}; border-bottom:1px solid {C['border']};")
        bl = QHBoxLayout(bar)
        bl.setContentsMargins(16, 10, 16, 10)

        icon = QLabel("📡")
        icon.setStyleSheet("font-size:18pt; background:transparent;")
        bl.addWidget(icon)

        title = QLabel("DISEÑADOR DE RADIOENLACE")
        title.setStyleSheet(
            f"font-size:13pt; font-weight:bold; color:{C['white']}; background:transparent;")
        bl.addWidget(title)

        sub = QLabel("SRI · Sistemas y Redes Inalambricas")
        sub.setStyleSheet(
            f"font-size:9pt; color:{C['muted']}; background:transparent; margin-left:10px;")
        bl.addWidget(sub)
        bl.addStretch()
        return bar

    def _build_tab_grafico(self) -> QWidget:
        tab = QWidget()
        tl = QVBoxLayout(tab)
        tl.setContentsMargins(0, 0, 0, 0)
        tl.setSpacing(0)
        toolbar = NavigationToolbar2QT(self.canvas, tab)
        toolbar.setStyleSheet(
            f"background:{C['panel2']}; color:{C['muted']}; border:none;")
        tl.addWidget(self.canvas)
        tl.addWidget(toolbar)
        return tab

    def _build_tab_tabla(self) -> QWidget:
        tab = QWidget()
        tl = QVBoxLayout(tab)
        tl.setContentsMargins(6, 6, 6, 6)

        cols = ["d₁ (km)", "d₂ (km)", "Topo (m)", "hi (m)",
                "Perf. Mod. (m)", "RF₁ (m)", "Zona Proh. (m)",
                "LOS (m)", "Margen (m)"]
        self.tbl_resultados = QTableWidget(0, len(cols))
        self.tbl_resultados.setHorizontalHeaderLabels(cols)
        self.tbl_resultados.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch)
        self.tbl_resultados.verticalHeader().setVisible(False)
        self.tbl_resultados.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers)
        self.tbl_resultados.setAlternatingRowColors(False)
        tl.addWidget(self.tbl_resultados)
        return tab

    def _build_tab_balance(self) -> QWidget:
        tab = QWidget()
        tl = QVBoxLayout(tab)
        tl.setContentsMargins(20, 20, 20, 20)
        tl.setSpacing(0)

        title = QLabel("Balance del Enlace de Radiofrecuencia")
        title.setStyleSheet(
            f"font-size:13pt; font-weight:bold; color:{C['white']}; margin-bottom:12px;")
        tl.addWidget(title)
        tl.addWidget(_h_line())
        tl.addSpacing(12)

        grid = QGridLayout()
        grid.setSpacing(8)
        grid.setColumnStretch(1, 1)

        fields = [
            ("Distancia total:",          "d_total",  "km"),
            ("Atenuación espacio libre:", "a_el",     "dB"),
            ("Atenuación por fading:",    "a_fading", "dB"),
            ("Atenuación total:",         "a_total",  "dB"),
            ("Ganancia mínima/antena:",   "g_min",    "dB"),
            ("Enlace despejado:",         "despejado",""),
        ]
        self.bal_labels: dict[str, QLabel] = {}
        for row, (text, key, unit) in enumerate(fields):
            lbl_t = QLabel(text)
            lbl_t.setStyleSheet(
                f"color:{C['muted']}; font-size:9.5pt; min-width:210px;")
            lbl_v = QLabel("—")
            lbl_v.setObjectName("lblResult")
            lbl_u = QLabel(unit)
            lbl_u.setStyleSheet(f"color:{C['muted']}; font-size:9pt;")
            grid.addWidget(lbl_t, row, 0)
            grid.addWidget(lbl_v, row, 1)
            grid.addWidget(lbl_u, row, 2)
            self.bal_labels[key] = lbl_v

        tl.addLayout(grid)
        tl.addSpacing(16)
        tl.addWidget(_h_line())
        tl.addSpacing(12)

        eq_title = QLabel("Ecuación del enlace aplicada:")
        eq_title.setStyleSheet(
            f"font-weight:bold; color:{C['text']}; font-size:10pt;")
        tl.addWidget(eq_title)
        tl.addSpacing(6)

        self.lbl_eq = QLabel("")
        self.lbl_eq.setStyleSheet(
            f"font-family:'Consolas','Courier New',monospace; font-size:9pt;"
            f"color:{C['muted']}; background:{C['panel2']};"
            f"border:1px solid {C['border']}; border-radius:6px; padding:12px 16px;")
        self.lbl_eq.setWordWrap(True)
        tl.addWidget(self.lbl_eq)
        tl.addStretch()
        return tab

    # ── Lógica principal ───────────────────────────────────────
    def _calcular(self) -> None:
        self.status.showMessage("Calculando…")
        from PyQt6.QtWidgets import QApplication
        QApplication.processEvents()

        try:
            d, h   = self.panel.get_perfil()
            p      = self.panel.get_params()
            titulo = self.panel.get_titulo()

            res = calcular_enlace(
                d, h,
                f_ghz   = p["freq"],
                k       = p["k"],
                Q       = p["Q"],
                sigma   = p["sigma"],
                b       = p["b"],
                h_ant_a = p["h_a"],
                h_ant_b = p["h_b"],
                p_tx    = p["ptx"],
                sens    = p["sens"],
                a_cables= p["cables"],
            )
        except Exception as ex:
            QMessageBox.critical(self, "Error de entrada", str(ex))
            self.status.showMessage("Error en los datos de entrada.")
            return

        self._fill_tabla_resultados(d, h, res)
        self._fill_balance(res, p["ptx"], p["sens"], p["cables"])
        self.canvas.plot(d, h, res, titulo)
        self.tabs.setCurrentIndex(0)

        ok  = res["despejado"]
        msg = "✅  Enlace DESPEJADO  |  " if ok else "⚠️  ENLACE OBSTRUIDO  |  "
        msg += (f"A_EL = {res['a_el']:.2f} dB  |  "
                f"A_fading = {res['a_fading']:.2f} dB  |  "
                f"G_mín = {res['g_min']:.2f} dB/antena")
        self.status.showMessage(msg)

    def _limpiar(self) -> None:
        self.tbl_resultados.setRowCount(0)
        for lbl in self.bal_labels.values():
            lbl.setText("—")
            lbl.setStyleSheet(
                f"font-family:'Consolas',monospace; font-size:10pt;"
                f"font-weight:bold; color:{C['accent']};")
        self.lbl_eq.setText("")
        self.canvas.fig.clear()
        self.canvas.draw()
        self.status.showMessage("Listo.")

    # ── Relleno de resultados ──────────────────────────────────
    def _fill_tabla_resultados(self, d, h, res) -> None:
        self.tbl_resultados.setRowCount(0)
        pc = res["pc"]
        for i in range(len(d)):
            d2 = res["d_total"] - d[i]
            mf = res["margen"][i]
            vals = [
                f"{d[i]:.1f}", f"{d2:.1f}", f"{h[i]:.1f}",
                f"{res['hi'][i]:.2f}", f"{res['perf_mod'][i]:.2f}",
                f"{res['rf1'][i]:.2f}", f"{res['zona_pro'][i]:.2f}",
                f"{res['los'][i]:.2f}", f"{mf:.2f}",
            ]
            self.tbl_resultados.insertRow(i)
            for col, val in enumerate(vals):
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if i == pc:
                    item.setForeground(QColor(C['yellow']))
                    item.setBackground(QColor("#1a1200"))
                elif mf < 0:
                    item.setForeground(QColor(C['red']))
                    item.setBackground(QColor("#1a0000"))
                elif mf > 0:
                    item.setBackground(QColor("#0a1a0a"))
                self.tbl_resultados.setItem(i, col, item)

    def _fill_balance(self, res, ptx, sens, cables) -> None:
        self.bal_labels["d_total"].setText(f"{res['d_total']:.1f}")
        self.bal_labels["a_el"].setText(f"{res['a_el']:.2f}")
        self.bal_labels["a_fading"].setText(f"{res['a_fading']:.2f}")
        self.bal_labels["a_total"].setText(f"{res['a_total']:.2f}")
        self.bal_labels["g_min"].setText(f"{res['g_min']:.2f}")

        ok  = res["despejado"]
        lbl = self.bal_labels["despejado"]
        lbl.setText("SÍ  ✅" if ok else "NO  ❌")
        lbl.setStyleSheet(
            f"font-weight:bold; font-size:10pt;"
            f"color:{C['green'] if ok else C['red']};")

        self.lbl_eq.setText(
            f"P_Rx  =  P_Tx  +  G_A  +  G_B  −  A_EL  −  A_fading  −  A_cables\n\n"
            f"P_Rx  =  {ptx}  +  G  +  G  −  {res['a_el']:.2f}"
            f"  −  {res['a_fading']:.2f}  −  {cables}\n\n"
            f"Condición:  P_Rx ≥ {sens} dBm\n\n"
            f"⟹  2·G  ≥  {sens} − {ptx} + {res['a_el']:.2f}"
            f" + {res['a_fading']:.2f} + {cables}"
            f"  =  {res['g_min']*2:.2f} dB\n\n"
            f"⟹  G_mínima por antena  =  {res['g_min']:.2f} dB"
        )
