"""
Vista de Inventario (productos).

El administrador puede dar de alta, editar y eliminar productos; el vendedor
solo consulta. Incluye buscador y filtro por categoría, y resalta en rojo los
productos por debajo de su existencia mínima.
"""

import tkinter as tk
from tkinter import messagebox

from interfaz import tema, componentes
from modelos.producto import Producto
from repositorios.producto_repo import ProductoRepositorio
from repositorios.categoria_repo import CategoriaRepositorio

TODAS = "Todas las categorías"


class VistaProductos(tk.Frame):

    def __init__(self, padre, app):
        super().__init__(padre, bg=tema.FONDO)
        self._app = app
        self._solo_lectura = not app.usuario.es_administrador()
        self._repo = ProductoRepositorio()
        self._repo_cat = CategoriaRepositorio()
        self._id_seleccionado = None
        self._mapa_categorias = {}
        self._construir()
        self._cargar_categorias()
        self._recargar()

    def _construir(self):
        descripcion = ("Consulta las existencias disponibles."
                       if self._solo_lectura
                       else "Administra el catálogo de productos.")
        componentes.encabezado_vista(self, "Inventario", descripcion)

        cuerpo = tk.Frame(self, bg=tema.FONDO)
        cuerpo.pack(fill="both", expand=True)

        # --- Tabla ---
        izquierda = tk.Frame(cuerpo, bg=tema.FONDO)
        izquierda.pack(side="left", fill="both", expand=True)

        tarjeta = componentes.Tarjeta(izquierda)
        tarjeta.pack(fill="both", expand=True)

        # Barra de filtros
        filtros = tk.Frame(tarjeta.interior, bg=tema.SUPERFICIE)
        filtros.pack(fill="x", padx=20, pady=(18, 12))

        self._campo_busqueda = componentes.Campo(filtros, "BUSCAR", ancho=24)
        self._campo_busqueda.pack(side="left")
        self._campo_busqueda.entrada.bind(
            "<KeyRelease>", lambda e: self._recargar())

        self._lista_filtro = componentes.CampoLista(filtros, "CATEGORÍA",
                                                    ancho=20)
        self._lista_filtro.pack(side="left", padx=(14, 0))
        self._lista_filtro.combo.bind("<<ComboboxSelected>>",
                                      lambda e: self._recargar())

        self._contador = tk.Label(filtros, text="", bg=tema.SUPERFICIE,
                                  fg=tema.TEXTO_SUAVE, font=tema.FUENTE_BASE)
        self._contador.pack(side="right", pady=(14, 0))

        columnas = [
            ("nombre", "Producto", 200, "w"),
            ("categoria", "Categoría", 130, "w"),
            ("precio", "Precio", 90, "e"),
            ("minimo", "Mínimo", 80, "center"),
            ("actual", "Existencia", 90, "center"),
        ]
        contenedor, self._tabla = componentes.crear_tabla(
            tarjeta.interior, columnas, altura=14)
        contenedor.pack(fill="both", expand=True, padx=20, pady=(0, 18))
        self._tabla.bind("<<TreeviewSelect>>", self._al_seleccionar)

        if self._solo_lectura:
            return

        # --- Formulario lateral ---
        derecha = tk.Frame(cuerpo, bg=tema.FONDO, width=270)
        derecha.pack(side="right", fill="y", padx=(18, 0))
        derecha.pack_propagate(False)

        panel = componentes.Tarjeta(derecha)
        panel.pack(fill="both", expand=True)

        form = tk.Frame(panel.interior, bg=tema.SUPERFICIE)
        form.pack(fill="both", expand=True, padx=20, pady=20)

        self._titulo_form = tk.Label(form, text="Nuevo producto",
                                     bg=tema.SUPERFICIE, fg=tema.TEXTO,
                                     font=tema.FUENTE_SUBTITULO)
        self._titulo_form.pack(anchor="w", pady=(0, 16))

        self._campo_nombre = componentes.Campo(form, "NOMBRE")
        self._campo_nombre.pack(fill="x", pady=(0, 10))

        self._lista_categoria = componentes.CampoLista(form, "CATEGORÍA")
        self._lista_categoria.pack(fill="x", pady=(0, 10))

        self._campo_precio = componentes.Campo(form, "PRECIO")
        self._campo_precio.pack(fill="x", pady=(0, 10))

        fila_stock = tk.Frame(form, bg=tema.SUPERFICIE)
        fila_stock.pack(fill="x", pady=(0, 16))
        self._campo_min = componentes.Campo(fila_stock, "STOCK MÍN.", ancho=10)
        self._campo_min.pack(side="left", fill="x", expand=True,
                             padx=(0, 8))
        self._campo_act = componentes.Campo(fila_stock, "EXISTENCIA",
                                            ancho=10)
        self._campo_act.pack(side="left", fill="x", expand=True)

        componentes.Boton(form, "Guardar", self._guardar).pack(fill="x",
                                                               pady=(0, 8))
        componentes.Boton(form, "Nuevo", self._limpiar,
                          variante="secundario").pack(fill="x", pady=(0, 8))
        componentes.Boton(form, "Eliminar", self._eliminar,
                          variante="peligro").pack(fill="x")

    # --- Datos -----------------------------------------------------------

    def _cargar_categorias(self):
        categorias = self._repo_cat.listar()
        self._mapa_categorias = {c.nombre: c.id for c in categorias}
        nombres = list(self._mapa_categorias.keys())
        self._lista_filtro.opciones([TODAS] + nombres)
        self._lista_filtro.asignar(TODAS)
        if not self._solo_lectura:
            self._lista_categoria.opciones(nombres)

    def _recargar(self):
        for fila in self._tabla.get_children():
            self._tabla.delete(fila)

        busqueda = self._campo_busqueda.obtener().lower()
        filtro = self._lista_filtro.obtener()

        productos = self._repo.listar()
        if filtro and filtro != TODAS:
            id_cat = self._mapa_categorias.get(filtro)
            productos = [p for p in productos if p.id_categoria == id_cat]
        if busqueda:
            productos = [p for p in productos if busqueda in p.nombre.lower()]

        for i, p in enumerate(productos):
            etiqueta = "alerta" if p.necesita_reabastecer() else (
                "par" if i % 2 == 0 else "impar")
            self._tabla.insert(
                "", "end", iid=str(p.id), tags=(etiqueta,),
                values=(p.nombre, p.nombre_categoria or "—",
                        f"${p.precio:,.2f}", p.stock_min, p.stock_act))

        self._contador.config(text=f"{len(productos)} productos")

    def _al_seleccionar(self, evento=None):
        if self._solo_lectura:
            return
        seleccion = self._tabla.selection()
        if not seleccion:
            return
        producto = self._repo.obtener(int(seleccion[0]))
        if producto is None:
            return
        self._id_seleccionado = producto.id
        self._titulo_form.config(text="Editar producto")
        self._campo_nombre.asignar(producto.nombre)
        self._lista_categoria.asignar(producto.nombre_categoria or "")
        self._campo_precio.asignar(f"{producto.precio:.2f}")
        self._campo_min.asignar(producto.stock_min)
        self._campo_act.asignar(producto.stock_act)

    # --- Acciones --------------------------------------------------------

    def _guardar(self):
        try:
            producto = Producto(
                nombre=self._campo_nombre.obtener(),
                precio=self._campo_precio.obtener() or "0",
                stock_min=self._campo_min.obtener() or "0",
                stock_act=self._campo_act.obtener() or "0",
                id_categoria=self._mapa_categorias.get(
                    self._lista_categoria.obtener()),
            )
            if self._id_seleccionado is None:
                self._repo.crear(producto)
                mensaje = "Producto creado correctamente."
            else:
                producto.id = self._id_seleccionado
                self._repo.actualizar(producto)
                mensaje = "Producto actualizado correctamente."
            messagebox.showinfo("Listo", mensaje)
            self._limpiar()
            self._recargar()
        except ValueError as error:
            messagebox.showwarning("Dato inválido", str(error))
        except Exception as error:
            messagebox.showerror("Error", f"No se pudo guardar:\n{error}")

    def _eliminar(self):
        if self._id_seleccionado is None:
            messagebox.showinfo("Sin selección",
                                "Selecciona un producto de la tabla.")
            return
        if not messagebox.askyesno("Confirmar",
                                   "¿Eliminar el producto seleccionado?"):
            return
        try:
            self._repo.eliminar(self._id_seleccionado)
            self._limpiar()
            self._recargar()
        except Exception as error:
            messagebox.showerror("Error", f"No se pudo eliminar:\n{error}")

    def _limpiar(self):
        self._id_seleccionado = None
        self._titulo_form.config(text="Nuevo producto")
        for campo in (self._campo_nombre, self._campo_precio,
                      self._campo_min, self._campo_act):
            campo.limpiar()
        self._lista_categoria.limpiar()
        if self._tabla.selection():
            self._tabla.selection_remove(self._tabla.selection())
