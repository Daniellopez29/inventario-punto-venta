"""
Vista de Entradas de inventario.

Registra las compras o reabastecimientos, que suman existencia al producto.
Abajo aparece el historial completo de movimientos: las entradas en verde y
las salidas por venta en ámbar.
"""

import tkinter as tk
from tkinter import messagebox

from config import MOVIMIENTO_ENTRADA
from interfaz import tema, componentes
from repositorios.producto_repo import ProductoRepositorio
from repositorios.movimiento_repo import MovimientoRepositorio


class VistaMovimientos(tk.Frame):

    def __init__(self, padre, app):
        super().__init__(padre, bg=tema.FONDO)
        self._app = app
        self._repo_prod = ProductoRepositorio()
        self._repo_mov = MovimientoRepositorio()
        self._mapa_productos = {}
        self._construir()
        self._cargar_productos()
        self._recargar()

    def _construir(self):
        componentes.encabezado_vista(
            self, "Entradas de inventario",
            "Registra la mercancía que ingresa y revisa el historial.")

        # --- Formulario de entrada ---
        tarjeta = componentes.Tarjeta(self)
        tarjeta.pack(fill="x", pady=(0, 16))

        fila = tk.Frame(tarjeta.interior, bg=tema.SUPERFICIE)
        fila.pack(fill="x", padx=20, pady=18)

        self._lista_productos = componentes.CampoLista(fila, "PRODUCTO",
                                                       ancho=38)
        self._lista_productos.pack(side="left", fill="x", expand=True)

        self._campo_cantidad = componentes.Campo(fila, "CANTIDAD", ancho=10)
        self._campo_cantidad.pack(side="left", padx=14)

        contenedor_boton = tk.Frame(fila, bg=tema.SUPERFICIE)
        contenedor_boton.pack(side="left")
        tk.Label(contenedor_boton, text=" ", bg=tema.SUPERFICIE,
                 font=tema.FUENTE_PEQUENA).pack()
        componentes.Boton(contenedor_boton, "Registrar entrada",
                          self._registrar, variante="exito").pack()

        # --- Historial ---
        historial = componentes.Tarjeta(self)
        historial.pack(fill="both", expand=True)

        cabecera = tk.Frame(historial.interior, bg=tema.SUPERFICIE)
        cabecera.pack(fill="x", padx=20, pady=(18, 12))
        tk.Label(cabecera, text="Historial de movimientos",
                 bg=tema.SUPERFICIE, fg=tema.TEXTO,
                 font=tema.FUENTE_SUBTITULO).pack(side="left")

        leyenda = tk.Frame(cabecera, bg=tema.SUPERFICIE)
        leyenda.pack(side="right")
        componentes.etiqueta_estado(leyenda, "ENTRADAS", "exito")\
            .pack(side="left", padx=(0, 6))
        componentes.etiqueta_estado(leyenda, "SALIDAS", "alerta")\
            .pack(side="left")

        columnas = [
            ("fecha", "Fecha", 120, "center"),
            ("tipo", "Tipo", 110, "center"),
            ("cantidad", "Cantidad", 100, "center"),
            ("producto", "Producto", 320, "w"),
        ]
        contenedor, self._tabla = componentes.crear_tabla(
            historial.interior, columnas, altura=13)
        contenedor.pack(fill="both", expand=True, padx=20, pady=(0, 18))

    # --- Datos -----------------------------------------------------------

    def _cargar_productos(self):
        self._mapa_productos = {}
        etiquetas = []
        for p in self._repo_prod.listar():
            etiqueta = f"{p.nombre}  ·  existencia {p.stock_act}"
            self._mapa_productos[etiqueta] = p.id
            etiquetas.append(etiqueta)
        self._lista_productos.opciones(etiquetas)

    def _recargar(self):
        for fila in self._tabla.get_children():
            self._tabla.delete(fila)
        for m in self._repo_mov.listar():
            etiqueta = ("entrada" if m.tipo == MOVIMIENTO_ENTRADA
                        else "salida")
            signo = "+" if m.tipo == MOVIMIENTO_ENTRADA else "−"
            self._tabla.insert(
                "", "end", tags=(etiqueta,),
                values=(m.fecha, m.tipo.capitalize(),
                        f"{signo}{m.cantidad}", m.nombre_producto or "—"))

    # --- Acciones --------------------------------------------------------

    def _registrar(self):
        id_producto = self._mapa_productos.get(self._lista_productos.obtener())
        if id_producto is None:
            messagebox.showwarning("Falta producto",
                                   "Selecciona un producto de la lista.")
            return
        try:
            cantidad = int(self._campo_cantidad.obtener())
            if cantidad <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Cantidad inválida",
                                   "Escribe un número entero mayor a 0.")
            return

        try:
            self._repo_mov.registrar_entrada(id_producto, cantidad)
            messagebox.showinfo(
                "Listo", "Entrada registrada y existencia actualizada.")
            self._campo_cantidad.limpiar()
            self._cargar_productos()
            self._recargar()
        except Exception as error:
            messagebox.showerror("Error", f"No se pudo registrar:\n{error}")
