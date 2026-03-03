# 📡 Diseñador de Radioenlace – SRI

Aplicación de escritorio desarrollada en **Python (PyQt6 + Matplotlib)** para el análisis y diseño preliminar de radioenlaces punto a punto.

El proyecto surge como iniciativa académica durante la cursada de la materia **Sistemas y Redes Inalámbricas** en la carrera de Telecomunicaciones, con el objetivo de profundizar en los fundamentos matemáticos y físicos detrás del diseño de enlaces de microondas.

Aunque existen herramientas profesionales en el mercado, este desarrollo busca comprender e implementar desde cero los modelos de:

* Curvatura terrestre (factor k)
* Zona de Fresnel (1° elipsoide)
* Línea de vista (LOS)
* Atenuación de espacio libre
* Margen por fading (modelo simplificado)
* Balance de potencia del enlace

---

## 🚀 Características principales

* Interfaz gráfica profesional (tema oscuro)
* Carga manual de perfil topográfico
* Detección automática del punto crítico
* Visualización gráfica interactiva del perfil
* Tabla detallada de resultados punto a punto
* Cálculo de:

  * Atenuación FSPL
  * Atenuación por fading
  * Atenuación total
  * Ganancia mínima requerida por antena
* Indicador de enlace despejado / obstruido

---

## 📐 Modelos implementados

### Curvatura terrestre

[
h_i = \frac{d_1 d_2}{2 k R}
]

### Radio de Fresnel (1° zona)

[
F_1 = 17.32 \sqrt{\frac{d_1 d_2}{f_{MHz} d}}
]

### Atenuación de espacio libre

[
FSPL(dB) = 92.4 + 20\log(f_{GHz}) + 20\log(d_{km})
]

### Balance del enlace

[
P_{Rx} = P_{Tx} + G_A + G_B - A_{total}
]

---

## 🛠 Requisitos

* Python 3.10+
* PyQt6
* matplotlib
* numpy

Instalación:

```bash
pip install PyQt6 matplotlib numpy
```

---

## ▶️ Ejecución

```bash
python radioenlace_pyqt6.py
```

---

## 📊 Uso

1. Ingresar parámetros RF.
2. Cargar perfil topográfico (mínimo 3 puntos).
3. Configurar alturas de antenas y parámetros del equipo.
4. Presionar **CALCULAR Y GRAFICAR**.
5. Analizar:

   * Gráfico del perfil
   * Tabla de resultados
   * Balance del enlace

---

## 🎯 Objetivo del proyecto

* Aplicar teoría de propagación en un entorno práctico.
* Integrar telecomunicaciones con desarrollo de software.
* Comprender matemáticamente cada componente del diseño de radioenlaces.
* Construir una herramienta académica avanzada.

---

## ⚠ Limitaciones

* Modelo de fading simplificado.
* No implementa completamente ITU-R P.530.
* Orientado a diseño preliminar y uso académico.

---

## 📌 Próximas mejoras

* Criterio de despeje del 60% de Fresnel
* Validaciones físicas más estrictas
* Implementación de modelo ITU-R más completo
* Exportación de informes en PDF
* Cálculo directo de potencia recibida y margen real

---

## 👨‍💻 Autor

Proyecto desarrollado como iniciativa académica y de experimentación en ingeniería de telecomunicaciones.
