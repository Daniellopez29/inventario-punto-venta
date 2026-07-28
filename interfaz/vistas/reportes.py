"""
Vista de Reportes y estadística.

Reúne el análisis del punto 4.3 del proyecto: medidas de tendencia central
y dispersión, frecuencia de demanda, estimación de demanda futura y las
gráficas generadas con Matplotlib.
"""

import tkinter as tk
from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from interfaz import tema, componentes
from estadistica.analisis import AnalisisEstadistico


class VistaReportes(tk.Frame):

    def __init__(self, padre, app):
        super().__init__(padre, bg=tema.FONDO)
        self._app = app
        self._analisis = AnalisisEstadistico()
        self._construir()

    def _construir(self):
        componentes.encabezado_vista(
            self, "Reportes y estadística",
            "Análisis de las ventas registradas y estimación de demanda.")

        diario = self._analisis.resumen_ventas_diarias()
        mensual = self._analisis.resumen_ventas_mensuales()
        prediccion = self._analisis.promedio_movil()

        # --- Indicadores estadísticos ---
        fila = tk.Frame(self, bg=tema.FONDO)
        fila.pack(fill="x", pady=(0, 20))

        indicadores = [
            ("Promedio diario", f"${diario['promedio']:,.2f}", tema.TEXTO,
             f"sobre {diario['n']} días con ventas"),
            ("Desviación estándar", f"${diario['desviacion']:,.2f}",
             tema.ALERTA, "variación de las ventas diarias"),
            ("Promedio mensual", f"${mensual['promedio']:,.2f}", tema.TEXTO,
             f"sobre {mensual['n']} meses"),
            ("Demanda estimada", f"${prediccion:,.2f}", tema.ACENTO,
             "próximo día (promedio móvil)"),
        ]
        for titulo, valor, color, nota in indicadores:
            componentes.TarjetaIndicador(fila, titulo, valor, color, nota)\
                .pack(side="left", fill="both", expand=True, padx=(0, 14))

        # --- Pestañas con gráficas y detalle ---
        tarjeta = componentes.Tarjeta(self)
        tarjeta.pack(fill="both", expand=True)

        cuaderno = ttk.Notebook(tarjeta.interior, style="Moderno.TNotebook")
        cuaderno.pack(fill="both", expand=True, padx=16, pady=16)

        self._pestana_grafica(cuaderno, "Ventas por día",
                              self._analisis.figura_ventas_por_dia())
        self._pestana_grafica(cuaderno, "Más vendidos",
                              self._analisis.figura_productos_mas_vendidos())
        self._pestana_ranking(cuaderno)
        self._pestana_interpretacion(cuaderno, diario, prediccion)

    # --- Pestañas --------------------------------------------------------

    def _pestana_grafica(self, cuaderno, titulo, figura):
        marco = tk.Frame(cuaderno, bg=tema.SUPERFICIE)
        cuaderno.add(marco, text=titulo)
        lienzo = FigureCanvasTkAgg(figura, master=marco)
        lienzo.draw()
        lienzo.get_tk_widget().pack(fill="both", expand=True,
                                    padx=10, pady=10)

    def _pestana_ranking(self, cuaderno):
        marco = tk.Frame(cuaderno, bg=tema.SUPERFICIE)
        cuaderno.add(marco, text="Frecuencia de demanda")

        columnas = [
            ("posicion", "#", 50, "center"),
            ("producto", "Producto", 280, "w"),
            ("unidades", "Unidades vendidas", 160, "center"),
            ("participacion", "Participación", 140, "center"),
        ]
        contenedor, tabla = componentes.crear_tabla(marco, columnas,
                                                    altura=9)
        contenedor.pack(fill="both", expand=True, padx=12, pady=12)

        datos = self._analisis.productos_mas_vendidos(limite=10)
        total = sum(u for _, u in datos) or 1
        for i, (nombre, unidades) in enumerate(datos, start=1):
            tabla.insert(
                "", "end", tags=("par" if i % 2 else "impar",),
                values=(i, nombre, unidades,
                        f"{unidades / total * 100:.1f} %"))
        if not datos:
            tabla.insert("", "end",
                         values=("", "Aún no hay ventas registradas", "", ""))

    def _pestana_interpretacion(self, cuaderno, diario, prediccion):
        marco = tk.Frame(cuaderno, bg=tema.SUPERFICIE)
        cuaderno.add(marco, text="Interpretación")

        contenido = tk.Frame(marco, bg=tema.SUPERFICIE)
        contenido.pack(fill="both", expand=True, padx=24, pady=20)

        promedio = diario["promedio"]
        desviacion = diario["desviacion"]
        # Coeficiente de variación: qué tan dispersas están las ventas.
        variacion = (desviacion / promedio * 100) if promedio else 0

        if variacion == 0:
            lectura = ("No hay suficiente información para evaluar la "
                       "variabilidad de las ventas.")
        elif variacion < 25:
            lectura = ("Las ventas diarias son estables: se mantienen "
                       "cerca del promedio.")
        elif variacion < 50:
            lectura = ("Las ventas diarias presentan una variación "
                       "moderada respecto al promedio.")
        else:
            lectura = ("Las ventas diarias son muy irregulares: conviene "
                       "revisar los días de mayor y menor demanda.")

        bloques = [
            ("Medidas obtenidas",
             f"El promedio de venta diaria es de ${promedio:,.2f} con una "
             f"desviación estándar de ${desviacion:,.2f}. El coeficiente de "
             f"variación resulta de {variacion:.1f} %."),
            ("Lectura del resultado", lectura),
            ("Estimación de demanda",
             f"Aplicando el método de promedio móvil sobre los últimos días "
             f"registrados, se estima una venta aproximada de "
             f"${prediccion:,.2f} para el próximo día."),
            ("Alertas de existencia",
             "El sistema compara de forma automática la existencia actual "
             "contra el mínimo definido en cada producto y muestra los "
             "faltantes en la pantalla de inicio."),
        ]

        for titulo, texto in bloques:
            tk.Label(contenido, text=titulo, bg=tema.SUPERFICIE,
                     fg=tema.TEXTO, font=tema.FUENTE_SECCION)\
                .pack(anchor="w", pady=(0, 4))
            tk.Label(contenido, text=texto, bg=tema.SUPERFICIE,
                     fg=tema.TEXTO_SUAVE, font=tema.FUENTE_BASE,
                     wraplength=700, justify="left")\
                .pack(anchor="w", pady=(0, 16))
