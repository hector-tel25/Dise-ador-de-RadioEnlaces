"""
core/calculos.py
────────────────
Toda la matemática del radioenlace.
Sin dependencias de Qt ni Matplotlib: se puede importar y testear de forma
independiente o reutilizar en otros proyectos.
"""

import math


def calcular_enlace(
    distancias: list[float],
    alturas:    list[float],
    f_ghz:  float,
    k:      float,
    Q:      float,
    sigma:  float,
    b:      float,
    h_ant_a: float,
    h_ant_b: float,
    p_tx:   float,
    sens:   float,
    a_cables: float,
) -> dict:
    """
    Realiza el cálculo completo de un radioenlace punto a punto.

    Parámetros
    ----------
    distancias : lista de distancias desde el Sitio A [km]
    alturas    : lista de alturas del terreno [m]
    f_ghz      : frecuencia de trabajo [GHz]
    k          : factor de refracción atmosférica (típico 4/3)
    Q          : confiabilidad requerida (ej. 0.999)
    sigma      : factor de rugosidad del terreno (1 = intermedias)
    b          : factor climático (0.25 = mediterráneo)
    h_ant_a    : altura antena Sitio A sobre el terreno [m]
    h_ant_b    : altura antena Sitio B sobre el terreno [m]
    p_tx       : potencia del transmisor [dBm]
    sens       : sensibilidad mínima del receptor [dBm]
    a_cables   : pérdidas totales por cables y conectores [dB]

    Retorna
    -------
    dict con todas las magnitudes calculadas.
    """
    d_total = distancias[-1] - distancias[0]
    a_m     = 6370.0          # radio de la Tierra [km]
    f_mhz   = f_ghz * 1000.0  # frecuencia en MHz

    # 1. Corrección por curvatura de la Tierra ─────────────────
    #    hi = (d1 · d2) / (2 · k · a)   [km → m]
    hi = [
        (d1 * (d_total - d1)) / (2 * k * a_m) * 1000.0
        for d1 in distancias
    ]

    # 2. Perfil modificado ──────────────────────────────────────
    perf_mod = [alturas[i] + hi[i] for i in range(len(distancias))]

    # 3. Radio del 1° elipsoide de Fresnel ─────────────────────
    #    RF1 = 17.32 · √(d1·d2 / (f_MHz·d))   [m]
    rf1 = []
    for d1 in distancias:
        d2 = d_total - d1
        if d1 == 0 or d2 == 0:
            rf1.append(0.0)
        else:
            rf1.append(17.32 * math.sqrt((d1 * d2) / (f_mhz * d_total)))

    # 4. Zona Prohibida de Fresnel ─────────────────────────────
    zona_pro = [perf_mod[i] + rf1[i] for i in range(len(distancias))]

    # 5. Línea de Visión (LOS) ─────────────────────────────────
    ha_total = alturas[0]  + h_ant_a
    hb_total = alturas[-1] + h_ant_b
    los = [
        ha_total + (hb_total - ha_total) / d_total * d
        for d in distancias
    ]

    # 6. Margen sobre la Zona Prohibida ────────────────────────
    margen = [los[i] - zona_pro[i] for i in range(len(distancias))]
    despejado = all(m >= 0 for m in margen)

    # 7. Atenuación de espacio libre (Friis) ───────────────────
    #    A_EL = 92.4 + 20·log(f_GHz) + 20·log(d_km)
    a_el = 92.4 + 20 * math.log10(f_ghz) + 20 * math.log10(d_total)

    # 8. Atenuación por fading (Barnett-Vigants) ───────────────
    #    A_f = 30·log(d) + 10·log(6·σ·b·f) - 10·log(1-Q) - 70
    a_fading = (
        30 * math.log10(d_total)
        + 10 * math.log10(6 * sigma * b * f_ghz)
        - 10 * math.log10(1 - Q)
        - 70
    )

    # 9. Atenuación total y ganancia mínima ────────────────────
    a_total = a_el + a_fading + a_cables
    g_min   = (sens - p_tx + a_total) / 2.0

    # 10. Punto crítico (mayor déficit LOS - Zona Prohibida) ───
    pc = max(
        range(1, len(distancias) - 1),
        key=lambda i: zona_pro[i] - los[i],
    )

    return dict(
        d_total   = d_total,
        hi        = hi,
        perf_mod  = perf_mod,
        rf1       = rf1,
        zona_pro  = zona_pro,
        los       = los,
        margen    = margen,
        despejado = despejado,
        a_el      = a_el,
        a_fading  = a_fading,
        a_total   = a_total,
        g_min     = g_min,
        pc        = pc,
    )
