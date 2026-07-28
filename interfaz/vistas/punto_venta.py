"""
Vista de Punto de Venta.

Se divide en dos columnas: a la izquierda el carrito con los productos
agregados, a la derecha el panel de cobro con el total y las acciones.
"""

import tkinter as tk
from tkinter import messagebox
from datetime import date, datetime

from interfaz import tema, componentes
from modelos.venta import Venta, DetalleVenta
from repositorios.producto_repo import ProductoRepositorio
from repositorios.venta_repo import VentaRepositorio


class VistaPuntoVenta(tk.Frame):

    def __init__(self, padre, app):
        super().__init__(padre, bg=tema.FONDO)
        self._app = app
        self._repo_prod = ProductoRepositorio()
        self._repo_venta = VentaRepositorio()
        self._mapa_productos = {}
        self._carrito = []
        self._construir()
        self._cargar_productos()

    def _construir(self):
        componentes.encabezado_vista(
            self, "Punto de venta",
            "Agrega productos al carrito y registra la venta.")

        cuerpo = tk.Frame(self, bg=tema.FONDO)
        cuerpo.pack(fill="both", expand=True)

        # ================= Columna izquierda =================
        izquierda = tk.Frame(cuerpo, bg=tema.FONDO)
        izquierda.pack(side="left", fill="both", expand=True, padx=(0, 18))

        # --- Selección de producto ---
        seleccion = componentes.Tarjeta(izquierda)
        seleccion.pack(fill="x", pady=(0, 14))

        fila = tk.Frame(seleccion.interior, bg=tema.SUPERFICIE)
        fila.pack(fill="x", padx=20, pady=18)

        self._lista_productos = componentes.CampoLista(fila, "PRODUCTO",
                                                       ancho=34)
        self._lista_productos.pack(side="left", fill="x", expand=True)

        self._campo_cantidad = componentes.Campo(fila, "CANTIDAD", ancho=8)
        self._campo_cantidad.pack(side="left", padx=(14, 14))
        self._campo_cantidad.asignar("1")

        contenedor_boton = tk.Frame(fila, bg=tema.SUPERFICIE)
        contenedor_boton.pack(side="left")
        tk.Label(contenedor_boton, text=" ", bg=tema.SUPERFICIE,
                 font=tema.FUENTE_PEQUENA).pack()
        componentes.Boton(contenedor_boton, "Agregar",
                          self._agregar_al_carrito).pack()

        # --- Carrito ---
        tarjeta_carrito = componentes.Tarjeta(izquierda)
        tarjeta_carrito.pack(fill="both", expand=True)

        cabecera = tk.Frame(tarjeta_carrito.interior, bg=tema.SUPERFICIE)
        cabecera.pack(fill="x", padx=20, pady=(16, 10))
        tk.Label(cabecera, text="Carrito", bg=tema.SUPERFICIE, fg=tema.TEXTO,
                 font=tema.FUENTE_SUBTITULO).pack(side="left")
        self._etiqueta_articulos = tk.Label(
            cabecera, text="0 artículos", bg=tema.SUPERFICIE,
            fg=tema.TEXTO_SUAVE, font=tema.FUENTE_BASE)
        self._etiqueta_articulos.pack(side="right")

        columnas = [
            ("producto", "Producto", 240, "w"),
            ("cantidad", "Cant.", 70, "center"),
            ("precio", "Precio", 100, "e"),
            ("subtotal", "Subtotal", 110, "e"),
        ]
        contenedor, self._tabla = componentes.crear_tabla(
            tarjeta_carrito.interior, columnas, altura=11)
        contenedor.pack(fill="both", expand=True, padx=20, pady=(0, 18))

        # ================= Columna derecha =================
        derecha = tk.Frame(cuerpo, bg=tema.FONDO, width=280)
        derecha.pack(side="right", fill="y")
        derecha.pack_propagate(False)

        panel = componentes.Tarjeta(derecha)
        panel.pack(fill="both", expand=True)

        interior = tk.Frame(panel.interior, bg=tema.SUPERFICIE)
        interior.pack(fill="both", expand=True, padx=22, pady=22)

        tk.Label(interior, text="RESUMEN", bg=tema.SUPERFICIE,
                 fg=tema.TEXTO_SUAVE, font=(tema.FAMILIA, 8, "bold"))\
            .pack(anchor="w")

        self._etiqueta_conteo = tk.Label(
            interior, text="0 productos distintos", bg=tema.SUPERFICIE,
            fg=tema.TEXTO_SUAVE, font=tema.FUENTE_BASE)
        self._etiqueta_conteo.pack(anchor="w", pady=(12, 0))

        self._etiqueta_unidades = tk.Label(
            interior, text="0 unidades", bg=tema.SUPERFICIE,
            fg=tema.TEXTO_SUAVE, font=tema.FUENTE_BASE)
        self._etiqueta_unidades.pack(anchor="w")

        tk.Frame(interior, bg=tema.BORDE, height=1).pack(fill="x", pady=18)

        tk.Label(interior, text="TOTAL A PAGAR", bg=tema.SUPERFICIE,
                 fg=tema.TEXTO_SUAVE, font=(tema.FAMILIA, 8, "bold"))\
            .pack(anchor="w")
        self._etiqueta_total = tk.Label(
            interior, text="$0.00", bg=tema.SUPERFICIE, fg=tema.TEXTO,
            font=(tema.FAMILIA, 30, "bold"))
        self._etiqueta_total.pack(anchor="w", pady=(4, 22))

        componentes.Boton(interior, "Cobrar venta", self._cobrar,
                          variante="exito").pack(fill="x", pady=(0, 8))
        componentes.Boton(interior, "Quitar seleccionado",
                          self._quitar_seleccionado,
                          variante="secundario").pack(fill="x", pady=(0, 8))
        componentes.Boton(interior, "Vaciar carrito", self._vaciar,
                          variante="secundario").pack(fill="x")

    # --- Datos -----------------------------------------------------------

    def _cargar_productos(self):
        self._mapa_productos = {}
        etiquetas = []
        for p in self._repo_prod.listar():
            etiqueta = f"{p.nombre}  ·  ${p.precio:.2f}  ·  stock {p.stock_act}"
            self._mapa_productos[etiqueta] = p
            etiquetas.append(etiqueta)
        self._lista_productos.opciones(etiquetas)

    def _refrescar(self):
        for fila in self._tabla.get_children():
            self._tabla.delete(fila)
        for i, d in enumerate(self._carrito):
            self._tabla.insert(
                "", "end", tags=("par" if i % 2 == 0 else "impar",),
                values=(d.nombre_producto, d.cantidad,
                        f"${d.precio_unitario:.2f}", f"${d.subtotal:.2f}"))

        total = sum(d.subtotal for d in self._carrito)
        unidades = sum(d.cantidad for d in self._carrito)
        self._etiqueta_total.config(text=f"${total:,.2f}")
        self._etiqueta_conteo.config(
            text=f"{len(self._carrito)} productos distintos")
        self._etiqueta_unidades.config(text=f"{unidades} unidades")
        self._etiqueta_articulos.config(text=f"{len(self._carrito)} artículos")

    # --- Acciones --------------------------------------------------------

    def _agregar_al_carrito(self):
        producto = self._mapa_productos.get(self._lista_productos.obtener())
        if producto is None:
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

        reservado = sum(d.cantidad for d in self._carrito
                        if d.id_producto == producto.id)
        if not producto.hay_existencia(cantidad + reservado):
            messagebox.showwarning(
                "Stock insuficiente",
                f"Solo hay {producto.stock_act} unidades de "
                f"'{producto.nombre}'.")
            return

        self._carrito.append(DetalleVenta(
            id_producto=producto.id, cantidad=cantidad,
            precio_unitario=producto.precio,
            nombre_producto=producto.nombre))
        self._campo_cantidad.asignar("1")
        self._refrescar()

    def _quitar_seleccionado(self):
        seleccion = self._tabla.selection()
        if not seleccion:
            messagebox.showinfo("Sin selección",
                                "Selecciona una fila del carrito.")
            return
        del self._carrito[self._tabla.index(seleccion[0])]
        self._refrescar()

    def _vaciar(self):
        self._carrito.clear()
        self._refrescar()

    def _cobrar(self):
        if not self._carrito:
            messagebox.showwarning("Carrito vacío",
                                   "Agrega productos antes de cobrar.")
            return

        total = sum(d.subtotal for d in self._carrito)
        if not messagebox.askyesno(
                "Confirmar venta",
                f"Total a cobrar: ${total:,.2f}\n\n¿Registrar la venta?"):
            return

        venta = Venta(id_usuario=self._app.usuario.id,
                      fecha=date.today().isoformat(),
                      hora=datetime.now().strftime("%H:%M:%S"))
        for detalle in self._carrito:
            venta.agregar_detalle(detalle)

        try:
            id_venta = self._repo_venta.registrar_venta(venta)
            messagebox.showinfo(
                "Venta registrada",
                f"Venta #{id_venta} guardada correctamente.\n"
                f"Total: ${total:,.2f}")
            self._vaciar()
            self._cargar_productos()
        except Exception as error:
            messagebox.showerror("Error",
                                 f"No se pudo registrar la venta:\n{error}")
