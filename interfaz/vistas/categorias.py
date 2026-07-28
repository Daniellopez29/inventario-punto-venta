"""
Vista de Categorías.

Alta, edición y baja de las categorías que agrupan a los productos.
Muestra cuántos productos tiene cada una.
"""

import tkinter as tk
from tkinter import messagebox

from interfaz import tema, componentes
from modelos.categoria import Categoria
from repositorios.categoria_repo import CategoriaRepositorio
from repositorios.producto_repo import ProductoRepositorio


class VistaCategorias(tk.Frame):

    def __init__(self, padre, app):
        super().__init__(padre, bg=tema.FONDO)
        self._app = app
        self._repo = CategoriaRepositorio()
        self._repo_prod = ProductoRepositorio()
        self._id_seleccionado = None
        self._construir()
        self._recargar()

    def _construir(self):
        componentes.encabezado_vista(
            self, "Categorías",
            "Organiza los productos por tipo para facilitar su búsqueda.")

        cuerpo = tk.Frame(self, bg=tema.FONDO)
        cuerpo.pack(fill="both", expand=True)

        # --- Tabla ---
        tarjeta = componentes.Tarjeta(cuerpo)
        tarjeta.pack(side="left", fill="both", expand=True)

        cabecera = tk.Frame(tarjeta.interior, bg=tema.SUPERFICIE)
        cabecera.pack(fill="x", padx=20, pady=(18, 12))
        tk.Label(cabecera, text="Listado", bg=tema.SUPERFICIE, fg=tema.TEXTO,
                 font=tema.FUENTE_SUBTITULO).pack(side="left")
        self._contador = tk.Label(cabecera, text="", bg=tema.SUPERFICIE,
                                  fg=tema.TEXTO_SUAVE, font=tema.FUENTE_BASE)
        self._contador.pack(side="right")

        columnas = [
            ("nombre", "Nombre", 180, "w"),
            ("descripcion", "Descripción", 280, "w"),
            ("productos", "Productos", 100, "center"),
        ]
        contenedor, self._tabla = componentes.crear_tabla(
            tarjeta.interior, columnas, altura=14)
        contenedor.pack(fill="both", expand=True, padx=20, pady=(0, 18))
        self._tabla.bind("<<TreeviewSelect>>", self._al_seleccionar)

        # --- Formulario ---
        derecha = tk.Frame(cuerpo, bg=tema.FONDO, width=270)
        derecha.pack(side="right", fill="y", padx=(18, 0))
        derecha.pack_propagate(False)

        panel = componentes.Tarjeta(derecha)
        panel.pack(fill="both", expand=True)

        form = tk.Frame(panel.interior, bg=tema.SUPERFICIE)
        form.pack(fill="both", expand=True, padx=20, pady=20)

        self._titulo_form = tk.Label(form, text="Nueva categoría",
                                     bg=tema.SUPERFICIE, fg=tema.TEXTO,
                                     font=tema.FUENTE_SUBTITULO)
        self._titulo_form.pack(anchor="w", pady=(0, 16))

        self._campo_nombre = componentes.Campo(form, "NOMBRE")
        self._campo_nombre.pack(fill="x", pady=(0, 12))

        tk.Label(form, text="DESCRIPCIÓN", bg=tema.SUPERFICIE,
                 fg=tema.TEXTO_SUAVE, font=tema.FUENTE_PEQUENA)\
            .pack(anchor="w", pady=(0, 4))
        self._texto_desc = tk.Text(form, height=5, font=tema.FUENTE_BASE,
                                   bg=tema.SUPERFICIE, fg=tema.TEXTO,
                                   relief="solid", bd=1,
                                   highlightthickness=0, padx=8, pady=6,
                                   wrap="word")
        self._texto_desc.configure(highlightbackground=tema.BORDE_FUERTE)
        self._texto_desc.pack(fill="x", pady=(0, 16))

        componentes.Boton(form, "Guardar", self._guardar).pack(fill="x",
                                                               pady=(0, 8))
        componentes.Boton(form, "Nueva", self._limpiar,
                          variante="secundario").pack(fill="x", pady=(0, 8))
        componentes.Boton(form, "Eliminar", self._eliminar,
                          variante="peligro").pack(fill="x")

    # --- Datos -----------------------------------------------------------

    def _recargar(self):
        for fila in self._tabla.get_children():
            self._tabla.delete(fila)

        categorias = self._repo.listar()
        productos = self._repo_prod.listar()
        for i, c in enumerate(categorias):
            cuantos = sum(1 for p in productos if p.id_categoria == c.id)
            self._tabla.insert(
                "", "end", iid=str(c.id),
                tags=("par" if i % 2 == 0 else "impar",),
                values=(c.nombre, c.descripcion or "—", cuantos))
        self._contador.config(text=f"{len(categorias)} categorías")

    def _al_seleccionar(self, evento=None):
        seleccion = self._tabla.selection()
        if not seleccion:
            return
        categoria = self._repo.obtener(int(seleccion[0]))
        if categoria is None:
            return
        self._id_seleccionado = categoria.id
        self._titulo_form.config(text="Editar categoría")
        self._campo_nombre.asignar(categoria.nombre)
        self._texto_desc.delete("1.0", tk.END)
        self._texto_desc.insert("1.0", categoria.descripcion)

    # --- Acciones --------------------------------------------------------

    def _guardar(self):
        try:
            categoria = Categoria(
                nombre=self._campo_nombre.obtener(),
                descripcion=self._texto_desc.get("1.0", tk.END).strip())
            if self._id_seleccionado is None:
                self._repo.crear(categoria)
                mensaje = "Categoría creada correctamente."
            else:
                categoria.id = self._id_seleccionado
                self._repo.actualizar(categoria)
                mensaje = "Categoría actualizada correctamente."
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
                                "Selecciona una categoría de la tabla.")
            return
        if not messagebox.askyesno("Confirmar",
                                   "¿Eliminar la categoría seleccionada?"):
            return
        try:
            self._repo.eliminar(self._id_seleccionado)
            self._limpiar()
            self._recargar()
        except Exception as error:
            messagebox.showerror(
                "Error",
                "No se pudo eliminar. Puede tener productos asociados."
                f"\n\n{error}")

    def _limpiar(self):
        self._id_seleccionado = None
        self._titulo_form.config(text="Nueva categoría")
        self._campo_nombre.limpiar()
        self._texto_desc.delete("1.0", tk.END)
        if self._tabla.selection():
            self._tabla.selection_remove(self._tabla.selection())
