"""
Módulo de Probabilidad y Estadística.

A partir de los registros de ventas calcula:
  - Promedio y desviación estándar de ventas diarias y mensuales.
  - Frecuencia de demanda y ranking de productos más vendidos.
  - Estimación de demanda futura (promedio móvil y distribución normal).
  - Gráficas con Matplotlib.

Este módulo solo hace cálculos y genera figuras. No sabe nada de la
interfaz gráfica; eso mantiene el código desacoplado (código limpio).
"""

import math
import statistics

import matplotlib
matplotlib.use("Agg")  # backend sin ventana; útil para pruebas y para incrustar
import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from basedatos.conexion import ConexionBD


class AnalisisEstadistico:

    def __init__(self):
        self._conexion = ConexionBD().obtener()

    # --- Consultas de apoyo ---------------------------------------------

    def _totales_por_dia(self):
        """Devuelve lista de (fecha, total_vendido) agrupada por día."""
        cursor = self._conexion.execute(
            "SELECT fecha, SUM(total) AS total "
            "FROM ventas GROUP BY fecha ORDER BY fecha;"
        )
        return [(f["fecha"], f["total"]) for f in cursor.fetchall()]

    def _totales_por_mes(self):
        """Devuelve lista de (mes 'AAAA-MM', total_vendido) por mes."""
        cursor = self._conexion.execute(
            "SELECT substr(fecha, 1, 7) AS mes, SUM(total) AS total "
            "FROM ventas GROUP BY mes ORDER BY mes;"
        )
        return [(f["mes"], f["total"]) for f in cursor.fetchall()]

    def _cantidades_por_producto(self):
        """Total de unidades vendidas por producto (frecuencia de demanda)."""
        cursor = self._conexion.execute(
            """SELECT p.nombre AS nombre, SUM(d.cantidad) AS unidades
               FROM detalle_ventas d
               JOIN productos p ON d.id_producto = p.id
               GROUP BY p.id
               ORDER BY unidades DESC;"""
        )
        return [(f["nombre"], f["unidades"]) for f in cursor.fetchall()]

    # --- Estadística descriptiva ----------------------------------------

    def resumen_ventas_diarias(self):
        """Promedio y desviación estándar de los totales diarios."""
        valores = [total for _, total in self._totales_por_dia()]
        return self._promedio_y_desviacion(valores)

    def resumen_ventas_mensuales(self):
        """Promedio y desviación estándar de los totales mensuales."""
        valores = [total for _, total in self._totales_por_mes()]
        return self._promedio_y_desviacion(valores)

    @staticmethod
    def _promedio_y_desviacion(valores):
        """Calcula promedio y desviación estándar de una lista de números."""
        if not valores:
            return {"promedio": 0.0, "desviacion": 0.0, "n": 0}
        promedio = statistics.mean(valores)
        # pstdev = desviación estándar poblacional (evita error con n = 1)
        desviacion = statistics.pstdev(valores)
        return {
            "promedio": promedio,
            "desviacion": desviacion,
            "n": len(valores),
        }

    def productos_mas_vendidos(self, limite=5):
        """Ranking de los productos con mayor demanda."""
        return self._cantidades_por_producto()[:limite]

    # --- Predicción / estimación de demanda -----------------------------

    def promedio_movil(self, ventana=3):
        """
        Estima la demanda futura con un promedio móvil de los últimos
        'ventana' días. Es una predicción sencilla: el próximo día se
        parecerá al promedio reciente.
        """
        valores = [total for _, total in self._totales_por_dia()]
        if len(valores) < ventana or ventana <= 0:
            return statistics.mean(valores) if valores else 0.0
        return statistics.mean(valores[-ventana:])

    def probabilidad_supera(self, umbral):
        """
        Usando distribución normal, estima la probabilidad de que la venta
        de un día supere cierto 'umbral', a partir del promedio y la
        desviación de las ventas diarias históricas.
        """
        resumen = self.resumen_ventas_diarias()
        mu, sigma = resumen["promedio"], resumen["desviacion"]
        if sigma == 0:
            return 0.0
        # Probabilidad usando la función de distribución acumulada normal.
        z = (umbral - mu) / sigma
        prob_menor = 0.5 * (1 + math.erf(z / math.sqrt(2)))
        return 1 - prob_menor  # P(X > umbral)

    # --- Gráficas (Matplotlib) ------------------------------------------

    # Colores alineados con el tema visual de la interfaz.
    COLOR_ACENTO = "#4F46E5"
    COLOR_TEXTO = "#0F172A"
    COLOR_SUAVE = "#64748B"
    COLOR_REJILLA = "#E2E8F0"

    def _preparar_ejes(self, ejes, titulo, etiqueta_y):
        """Aplica un estilo limpio y moderno a una gráfica."""
        ejes.set_title(titulo, fontsize=11, fontweight="bold",
                       color=self.COLOR_TEXTO, pad=14, loc="left")
        ejes.set_ylabel(etiqueta_y, fontsize=9, color=self.COLOR_SUAVE)
        ejes.tick_params(colors=self.COLOR_SUAVE, labelsize=8, length=0)
        ejes.grid(axis="y", color=self.COLOR_REJILLA, linewidth=0.8)
        ejes.set_axisbelow(True)
        # Quitar el marco: solo se deja una línea base sutil.
        for lado in ("top", "right", "left"):
            ejes.spines[lado].set_visible(False)
        ejes.spines["bottom"].set_color(self.COLOR_REJILLA)

    def _sin_datos(self, ejes):
        ejes.text(0.5, 0.5, "Aún no hay ventas registradas",
                  ha="center", va="center", color=self.COLOR_SUAVE,
                  fontsize=10)
        ejes.set_xticks([])
        ejes.set_yticks([])
        for lado in ("top", "right", "left", "bottom"):
            ejes.spines[lado].set_visible(False)

    def figura_ventas_por_dia(self):
        """Gráfica de área con la evolución de las ventas diarias."""
        datos = self._totales_por_dia()
        figura = Figure(figsize=(6.4, 3.4), dpi=100, facecolor="white")
        ejes = figura.add_subplot(111)
        ejes.set_facecolor("white")

        if datos:
            fechas = [d[0] for d in datos]
            totales = [d[1] for d in datos]
            ejes.plot(fechas, totales, marker="o", color=self.COLOR_ACENTO,
                      linewidth=2, markersize=5,
                      markerfacecolor="white", markeredgewidth=2)
            ejes.fill_between(fechas, totales, color=self.COLOR_ACENTO,
                              alpha=0.10)
            self._preparar_ejes(ejes, "Ventas por día", "Total ($)")
            ejes.tick_params(axis="x", rotation=35)
        else:
            self._sin_datos(ejes)

        figura.tight_layout()
        return figura

    def figura_productos_mas_vendidos(self, limite=5):
        """Gráfica de barras horizontales con los productos más vendidos."""
        datos = self.productos_mas_vendidos(limite)
        figura = Figure(figsize=(6.4, 3.4), dpi=100, facecolor="white")
        ejes = figura.add_subplot(111)
        ejes.set_facecolor("white")

        if datos:
            # Se invierte el orden para que el más vendido quede arriba.
            nombres = [d[0] for d in datos][::-1]
            unidades = [d[1] for d in datos][::-1]
            barras = ejes.barh(nombres, unidades, color=self.COLOR_ACENTO,
                               height=0.55)
            # Etiqueta con la cifra al final de cada barra.
            for barra, valor in zip(barras, unidades):
                ejes.text(barra.get_width() + max(unidades) * 0.02,
                          barra.get_y() + barra.get_height() / 2,
                          str(valor), va="center", fontsize=9,
                          color=self.COLOR_SUAVE)
            self._preparar_ejes(ejes, "Productos más vendidos", "")
            ejes.grid(axis="y", visible=False)
            ejes.grid(axis="x", color=self.COLOR_REJILLA, linewidth=0.8)
            ejes.set_xlabel("Unidades vendidas", fontsize=9,
                            color=self.COLOR_SUAVE)
        else:
            self._sin_datos(ejes)

        figura.tight_layout()
        return figura
