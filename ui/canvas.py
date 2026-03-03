"""
ui/canvas.py
────────────
Canvas de Matplotlib embebido en Qt.

Funcionalidad interactiva:
  - Click izquierdo  → tooltip contextual según la zona clickeada
  - Click derecho    → cierra el tooltip
"""

import bisect

import matplotlib
matplotlib.use("QtAgg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.ticker as ticker
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.gridspec import GridSpec
from matplotlib.lines import Line2D

from PyQt6.QtWidgets import QSizePolicy

from config import C


class ProfileCanvas(FigureCanvasQTAgg):

    def __init__(self, parent=None):
        self.fig = plt.Figure(figsize=(12, 9), dpi=96)
        self.fig.patch.set_facecolor(C['bg'])
        super().__init__(self.fig)
        self.setParent(parent)
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        # Estado interno
        self._tooltip_ann = None
        self._crosshair_v = None
        self._crosshair_h = None
        self._dot         = None
        self._data        = None   # dict con d, h, res del último plot
        self._ax          = None

        self.mpl_connect("button_press_event", self._on_click)

    # ── Dibujo principal ───────────────────────────────────────
    def plot(self, distancias, alturas, res, titulo="Radioenlace"):
        self.fig.clear()
        self._tooltip_ann = None
        self._crosshair_v = None
        self._crosshair_h = None
        self._dot         = None
        self._data        = dict(d=distancias, h=alturas, res=res)

        gs = GridSpec(1, 1, figure=self.fig,
                      left=0.07, right=0.97, top=0.78, bottom=0.11)

        ax = self.fig.add_subplot(gs[0])
        self._ax = ax
        ax.set_facecolor(C['panel'])
        ax.tick_params(colors=C['white'], labelsize=9)
        for sp in ax.spines.values():
            sp.set_edgecolor(C['border'])
        ax.grid(color=C['border'], lw=0.5, alpha=0.6, zorder=0)
        ax.yaxis.label.set_color(C['white'])
        ax.xaxis.label.set_color(C['white'])

        d  = distancias
        pm = res['perf_mod']
        zp = res['zona_pro']
        lo = res['los']
        pc = res['pc']

        # Rellenos
        ax.fill_between(d, 0, alturas, color="#3d2b1a", alpha=1.0, zorder=1)
        ax.fill_between(d, alturas, pm,  color="#1a2a3a", alpha=0.85, zorder=2)
        ax.fill_between(d, pm, zp, color=C['orange'], alpha=0.55, zorder=3)
        ax.fill_between(d, pm, zp, color="none", hatch="xxxx",
                        edgecolor="#ffffff", linewidth=0.0, alpha=0.12, zorder=4)

        # Líneas
        ax.plot(d, alturas, color="#a07840", lw=1.5, zorder=5)
        ax.plot(d, pm, color=C['accent'],  lw=2.2, zorder=6)
        ax.plot(d, zp, color=C['orange'],  lw=2.5, ls="--",
                dash_capstyle="round", zorder=7)
        ax.plot(d, lo, color=C['green'],   lw=2.5, zorder=8)

        # Línea vertical del punto crítico
        ax.axvline(x=d[pc], color=C['red'], lw=1.3, ls=":", alpha=0.8, zorder=8)

        # Marcadores antenas
        ax.plot(d[0],  alturas[0],  marker="^", ms=12,
                color=C['green'], mew=0, zorder=11)
        ax.plot(d[-1], alturas[-1], marker="^", ms=12,
                color=C['green'], mew=0, zorder=11)
        ax.text(d[0]  + 0.5, alturas[0]  + 5,
                f"Sitio A  {alturas[0]:.0f}m",
                color=C['green'], fontsize=9, fontweight="bold", va="bottom")
        ax.text(d[-1] - 9,   alturas[-1] + 5,
                f"Sitio B  {alturas[-1]:.0f}m",
                color=C['green'], fontsize=9, fontweight="bold", va="bottom")

        # Hint interactivo
        ax.text(0.5, 0.01,
                "💡 Clic izquierdo para inspeccionar · Clic derecho para cerrar",
                transform=ax.transAxes, ha="center", va="bottom",
                color=C['muted'], fontsize=7.5, fontstyle="italic", zorder=20)

        ax.set_xlabel(f"Distancia desde Sitio A  (km)\n\n{titulo}", fontsize=9)
        ax.xaxis.label.set_color(C['white'])
        ax.set_ylabel("Altura (m)", fontsize=9)
        ax.set_xlim(d[0], d[-1])
        ax.set_ylim(bottom=0)
        ax.xaxis.set_major_locator(ticker.MultipleLocator(5))

        self._draw_legend()
        self.draw()

    def _draw_legend(self):
        legend_elements = [
            mpatches.Patch(facecolor="#3d2b1a", edgecolor="#a07840",
                           lw=1.5, label="Terreno"),
            mpatches.Patch(facecolor="#1a2a3a", edgecolor=C['accent'],
                           lw=1,   label="Curvatura tierra (hi)"),
            Line2D([0], [0], color=C['accent'], lw=2.2,
                   label="Perfil modificado"),
            mpatches.Patch(facecolor=C['orange'], alpha=0.55,
                           edgecolor=C['orange'], lw=1,
                           label="Zona de Fresnel (RF₁)"),
            Line2D([0], [0], color=C['orange'], lw=2.0, ls="--",
                   label="Zona Prohibida Fresnel"),
            Line2D([0], [0], color=C['green'], lw=2.5,
                   label="LOS  (línea de visión)"),
            Line2D([0], [0], color=C['red'], lw=1.3, ls=":",
                   label="Punto crítico"),
        ]
        leg = self.fig.legend(
            handles=legend_elements,
            loc="upper center", ncol=4, fontsize=8.5,
            framealpha=0.90, facecolor=C['panel2'], edgecolor=C['border'],
            labelcolor=C['white'],
            title="REFERENCIAS DEL GRÁFICO", title_fontsize=8.5,
            borderpad=0.8, labelspacing=0.5,
            handlelength=2.0, handletextpad=0.6, columnspacing=1.2,
            bbox_to_anchor=(0.5, 1.0),
        )
        leg.get_title().set_color(C['accent'])
        leg.get_title().set_fontweight("bold")

    # ── Interpolación lineal ───────────────────────────────────
    @staticmethod
    def _interp(x, xs, ys):
        i = bisect.bisect_right(xs, x) - 1
        i = max(0, min(i, len(xs) - 2))
        t = (x - xs[i]) / (xs[i+1] - xs[i]) if xs[i+1] != xs[i] else 0
        return ys[i] + t * (ys[i+1] - ys[i])

    # ── Determinar zona y generar texto del tooltip ────────────
    def _tooltip_info(self, xdata, ydata):
        """
        Devuelve (texto, color_borde, color_fondo) según la zona clickeada.
        Retorna (None, None, None) si el click está fuera de área válida.
        """
        dat = self._data
        d   = dat['d'];  h = dat['h'];  res = dat['res']
        pm  = res['perf_mod'];  zp = res['zona_pro']
        lo  = res['los'];       rf = res['rf1'];  hi = res['hi']
        pc  = res['pc']

        y_topo = self._interp(xdata, d, h)
        y_pm   = self._interp(xdata, d, pm)
        y_zp   = self._interp(xdata, d, zp)
        y_los  = self._interp(xdata, d, lo)
        y_hi   = self._interp(xdata, d, hi)
        y_rf1  = self._interp(xdata, d, rf)
        y_marg = y_los - y_zp
        d2     = d[-1] - xdata

        if ydata <= 0:
            return None, None, None

        if ydata <= y_topo:
            txt = (
                f"  TERRENO ORIGINAL  \n"
                f"  d₁ = {xdata:.1f} km  /  d₂ = {d2:.1f} km\n"
                f"  Altura terreno = {y_topo:.1f} m"
            )
            return txt, "#a07840", "#1a1000"

        if ydata <= y_pm:
            txt = (
                f"  CURVATURA DE LA TIERRA  \n"
                f"  d₁ = {xdata:.1f} km  /  d₂ = {d2:.1f} km\n"
                f"  Terreno original   = {y_topo:.1f} m\n"
                f"  Perfil modificado  = {y_pm:.1f} m\n"
                f"  Corrección hi      = +{y_hi:.2f} m"
            )
            return txt, C['accent'], "#001a2a"

        if ydata <= y_zp:
            txt = (
                f"  ZONA DE FRESNEL (1° elipsoide)  \n"
                f"  d₁ = {xdata:.1f} km  /  d₂ = {d2:.1f} km\n"
                f"  Perfil modificado  = {y_pm:.1f} m\n"
                f"  Radio RF₁          = {y_rf1:.2f} m\n"
                f"  Zona Prohibida     = {y_zp:.1f} m\n"
                f"  ⚠ El haz NO puede descender de aquí"
            )
            return txt, C['orange'], "#1a0d00"

        if ydata <= y_los:
            estado = "✅ Despejado" if y_marg >= 0 else "❌ Obstruido"
            txt = (
                f"  ESPACIO DE PROPAGACIÓN  \n"
                f"  d₁ = {xdata:.1f} km  /  d₂ = {d2:.1f} km\n"
                f"  Zona Prohibida     = {y_zp:.1f} m\n"
                f"  LOS (visión)       = {y_los:.1f} m\n"
                f"  Margen Fresnel     = {y_marg:.1f} m\n"
                f"  Estado: {estado}"
            )
            color = C['green'] if y_marg >= 0 else C['red']
            bg    = "#001a00"  if y_marg >= 0 else "#1a0000"
            return txt, color, bg

        # Por encima del LOS — verificar cercanía al punto crítico
        es_pc = abs(xdata - d[pc]) < (d[-1] - d[0]) * 0.05
        if es_pc:
            txt = (
                f"  PUNTO CRÍTICO DEL ENLACE  \n"
                f"  d₁ = {d[pc]:.0f} km\n"
                f"  Perfil modificado  = {pm[pc]:.1f} m\n"
                f"  Zona Prohibida     = {zp[pc]:.1f} m\n"
                f"  LOS en ese punto   = {lo[pc]:.1f} m\n"
                f"  Margen mínimo      = {res['margen'][pc]:.1f} m"
            )
            return txt, C['red'], "#1a0000"

        txt = (
            f"  POR ENCIMA DE LA LOS  \n"
            f"  d₁ = {xdata:.1f} km  /  d₂ = {d2:.1f} km\n"
            f"  LOS              = {y_los:.1f} m\n"
            f"  Zona Prohibida   = {y_zp:.1f} m\n"
            f"  Margen           = {y_marg:.1f} m"
        )
        return txt, C['muted'], C['panel2']

    # ── Limpiar elementos interactivos ────────────────────────
    def _clear_interactive(self):
        for attr in ('_tooltip_ann', '_crosshair_v', '_crosshair_h', '_dot'):
            obj = getattr(self, attr)
            if obj is not None:
                try:
                    obj.remove()
                except Exception:
                    pass
            setattr(self, attr, None)

    # ── Handler de click ───────────────────────────────────────
    def _on_click(self, event):
        if self._ax is None or self._data is None:
            return
        if event.inaxes != self._ax:
            return

        self._clear_interactive()

        if event.button == 3:        # click derecho → solo limpiar
            self.draw()
            return

        xc, yc = event.xdata, event.ydata
        txt, border_c, bg_c = self._tooltip_info(xc, yc)
        if txt is None:
            self.draw()
            return

        ax = self._ax

        # Crosshair
        self._crosshair_v = ax.axvline(
            x=xc, color=border_c, lw=0.9, ls="--", alpha=0.6, zorder=18)
        self._crosshair_h = ax.axhline(
            y=yc, color=border_c, lw=0.9, ls="--", alpha=0.6, zorder=18)
        self._dot, = ax.plot(
            xc, yc, "o", ms=7, color=border_c,
            zorder=19, mew=1.5, mec=C['white'])

        # Posición inteligente del tooltip
        xlim = ax.get_xlim();  ylim = ax.get_ylim()
        xrange = xlim[1] - xlim[0];  yrange = ylim[1] - ylim[0]
        xoff = xrange * 0.04  if xc < xlim[0] + xrange * 0.6 else -xrange * 0.04
        yoff = yrange * 0.12  if yc < ylim[0] + yrange * 0.5 else -yrange * 0.12
        ha   = "left"         if xc < xlim[0] + xrange * 0.6 else "right"

        self._tooltip_ann = ax.annotate(
            txt,
            xy=(xc, yc),
            xytext=(xc + xoff, yc + yoff),
            ha=ha, va="center",
            color=C['white'], fontsize=8.5, fontfamily="Consolas",
            arrowprops=dict(arrowstyle="-|>", color=border_c,
                            lw=1.2, mutation_scale=10),
            bbox=dict(boxstyle="round,pad=0.6", fc=bg_c,
                      ec=border_c, lw=1.5, alpha=0.96),
            zorder=20,
        )

        self.draw()
