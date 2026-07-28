"""
Vista de Inicio (panel de control).

Resume el estado del negocio en tarjetas: cuántos productos hay, cuáles
están por debajo del mínimo, cuánto se vendió hoy y el valor del inventario.
También lista las alertas de reabastecimiento.
"""

import tkinter as tk
from datetime import date

from interfaz import tema, componentes
from repositorios.producto_repo import ProductoRepositorio
from repositorios.venta_repo import VentaRepositorio


class VistaInicio(tk.Frame):

    def __init__(self, padre, app):
        super().__init__(padre, bg=tema.FONDO)
        self._app = app
        self._repo_prod = ProductoRepositorio()
        self._repo_venta = VentaRepositorio()
        self._construir()

    def _construir(self):
        nombre = self._app.usuario.nombre
        componentes.encabezado_vista(
            self, f"Hola, {nombre}",
            "Resumen general del inventario y las ventas del día.")

        productos = self._repo_prod.listar()
        bajos = self._repo_prod.listar_bajo_minimo()
        hoy = date.today().isoformat()
        ventas_hoy = self._repo_venta.listar(fecha_desde=hoy, fecha_hasta=hoy)
        total_hoy = sum(v["total"] for v in ventas_hoy)
        valor_inventario = sum(p.precio * p.stock_act for p in productos)

        # --- Fila de indicadores ---
        fila = tk.Frame(self, bg=tema.FONDO)
        fila.pack(fill="x", pady=(0, 22))

        indicadores = [
            ("Productos", str(len(productos)), tema.TEXTO,
             "registrados en catálogo"),
            ("Ventas de hoy", f"${total_hoy:,.2f}", tema.EXITO,
             f"{len(ventas_hoy)} transacciones"),
            ("Bajo mínimo", str(len(bajos)),
             tema.PELIGRO if bajos else tema.EXITO, "requieren reabastecer"),
            ("Valor inventario", f"${valor_inventario:,.2f}", tema.ACENTO,
             "precio por existencia"),
        ]
        for titulo, valor, color, nota in indicadores:
            tarjeta = componentes.TarjetaIndicador(fila, titulo, valor,
                                                   color, nota)
            tarjeta.pack(side="left", fill="both", expand=True, padx=(0, 14))

        # --- Alertas de reabastecimiento ---
        self._construir_alertas(bajos)

    def _construir_alertas(self, bajos):
        tarjeta = componentes.Tarjeta(self)
        tarjeta.pack(fill="both", expand=True)

        cabecera = tk.Frame(tarjeta.interior, bg=tema.SUPERFICIE)
        cabecera.pack(fill="x", padx=22, pady=(18, 12))

        tk.Label(cabecera, text="Alertas de reabastecimiento",
                 bg=tema.SUPERFICIE, fg=tema.TEXTO,
                 font=tema.FUENTE_SUBTITULO).pack(side="left")

        if bajos:
            componentes.etiqueta_estado(
                cabecera, f"{len(bajos)} PRODUCTOS", "peligro")\
                .pack(side="left", padx=10)
        else:
            componentes.etiqueta_estado(cabecera, "TODO EN ORDEN", "exito")\
                .pack(side="left", padx=10)

        if not bajos:
            tk.Label(tarjeta.interior,
                     text="Ningún producto está por debajo de su stock mínimo.",
                     bg=tema.SUPERFICIE, fg=tema.TEXTO_SUAVE,
                     font=tema.FUENTE_BASE).pack(anchor="w", padx=22,
                                                 pady=(0, 24))
            return

        columnas = [
            ("producto", "Producto", 260, "w"),
            ("categoria", "Categoría", 150, "w"),
            ("minimo", "Stock mínimo", 110, "center"),
            ("actual", "Stock actual", 110, "center"),
            ("faltante", "Faltante", 100, "center"),
        ]
        contenedor, tabla = componentes.crear_tabla(
            tarjeta.interior, columnas, altura=8)
        contenedor.pack(fill="both", expand=True, padx=22, pady=(0, 18))

        for p in bajos:
            tabla.insert("", "end", tags=("alerta",),
                         values=(p.nombre, p.nombre_categoria or "—",
                                 p.stock_min, p.stock_act,
                                 p.stock_min - p.stock_act))
