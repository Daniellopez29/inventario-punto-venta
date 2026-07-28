"""
Vista de Usuarios (solo administrador).

Permite crear y editar las cuentas del sistema con su nivel de permiso.
Las contraseñas se guardan siempre como hash, nunca en texto plano.
"""

import tkinter as tk
from tkinter import messagebox

from config import NIVELES_VALIDOS, NIVEL_ADMIN
from interfaz import tema, componentes
from modelos.usuario import Usuario
from repositorios.usuario_repo import UsuarioRepositorio


class VistaUsuarios(tk.Frame):

    def __init__(self, padre, app):
        super().__init__(padre, bg=tema.FONDO)
        self._app = app
        self._repo = UsuarioRepositorio()
        self._id_seleccionado = None
        self._construir()
        self._recargar()

    def _construir(self):
        componentes.encabezado_vista(
            self, "Usuarios",
            "Administra las cuentas y su nivel de acceso al sistema.")

        cuerpo = tk.Frame(self, bg=tema.FONDO)
        cuerpo.pack(fill="both", expand=True)

        # --- Tabla ---
        tarjeta = componentes.Tarjeta(cuerpo)
        tarjeta.pack(side="left", fill="both", expand=True)

        cabecera = tk.Frame(tarjeta.interior, bg=tema.SUPERFICIE)
        cabecera.pack(fill="x", padx=20, pady=(18, 12))
        tk.Label(cabecera, text="Cuentas registradas", bg=tema.SUPERFICIE,
                 fg=tema.TEXTO, font=tema.FUENTE_SUBTITULO).pack(side="left")
        self._contador = tk.Label(cabecera, text="", bg=tema.SUPERFICIE,
                                  fg=tema.TEXTO_SUAVE, font=tema.FUENTE_BASE)
        self._contador.pack(side="right")

        columnas = [
            ("usuario", "Usuario", 220, "w"),
            ("nivel", "Nivel de acceso", 180, "w"),
            ("permisos", "Alcance", 220, "w"),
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

        self._titulo_form = tk.Label(form, text="Nuevo usuario",
                                     bg=tema.SUPERFICIE, fg=tema.TEXTO,
                                     font=tema.FUENTE_SUBTITULO)
        self._titulo_form.pack(anchor="w", pady=(0, 16))

        self._campo_nombre = componentes.Campo(form, "USUARIO")
        self._campo_nombre.pack(fill="x", pady=(0, 10))

        self._campo_contrasena = componentes.Campo(form, "CONTRASEÑA",
                                                   oculto=True)
        self._campo_contrasena.pack(fill="x", pady=(0, 4))
        self._nota = tk.Label(
            form, text="Al editar, déjala vacía para no cambiarla.",
            bg=tema.SUPERFICIE, fg=tema.TEXTO_SUAVE,
            font=(tema.FAMILIA, 8), wraplength=210, justify="left")
        self._nota.pack(anchor="w", pady=(0, 10))

        self._lista_nivel = componentes.CampoLista(form, "NIVEL",
                                                   valores=NIVELES_VALIDOS)
        self._lista_nivel.pack(fill="x", pady=(0, 16))

        componentes.Boton(form, "Guardar", self._guardar).pack(fill="x",
                                                               pady=(0, 8))
        componentes.Boton(form, "Nuevo", self._limpiar,
                          variante="secundario").pack(fill="x", pady=(0, 8))
        componentes.Boton(form, "Eliminar", self._eliminar,
                          variante="peligro").pack(fill="x")

    # --- Datos -----------------------------------------------------------

    def _recargar(self):
        for fila in self._tabla.get_children():
            self._tabla.delete(fila)
        usuarios = self._repo.listar()
        for i, u in enumerate(usuarios):
            alcance = ("Acceso completo" if u.nivel == NIVEL_ADMIN
                       else "Ventas e inventario")
            self._tabla.insert(
                "", "end", iid=str(u.id),
                tags=("par" if i % 2 == 0 else "impar",),
                values=(u.nombre, u.nivel.capitalize(), alcance))
        self._contador.config(text=f"{len(usuarios)} usuarios")

    def _al_seleccionar(self, evento=None):
        seleccion = self._tabla.selection()
        if not seleccion:
            return
        valores = self._tabla.item(seleccion[0])["values"]
        self._id_seleccionado = int(seleccion[0])
        self._titulo_form.config(text="Editar usuario")
        self._campo_nombre.asignar(valores[0])
        self._lista_nivel.asignar(str(valores[1]).lower())
        self._campo_contrasena.limpiar()

    # --- Acciones --------------------------------------------------------

    def _guardar(self):
        nombre = self._campo_nombre.obtener()
        contrasena = self._campo_contrasena.entrada.get()
        nivel = self._lista_nivel.obtener()

        if not nivel:
            messagebox.showwarning("Falta el nivel",
                                   "Selecciona el nivel de acceso.")
            return
        try:
            if self._id_seleccionado is None:
                if not contrasena:
                    messagebox.showwarning(
                        "Falta contraseña",
                        "Escribe una contraseña para el nuevo usuario.")
                    return
                self._repo.crear(Usuario(nombre=nombre, nivel=nivel,
                                         contrasena=contrasena))
                mensaje = "Usuario creado correctamente."
            else:
                usuario = Usuario(nombre=nombre, nivel=nivel,
                                  contrasena=contrasena or None)
                usuario.id = self._id_seleccionado
                self._repo.actualizar(usuario)
                mensaje = "Usuario actualizado correctamente."
            messagebox.showinfo("Listo", mensaje)
            self._limpiar()
            self._recargar()
        except ValueError as error:
            messagebox.showwarning("Dato inválido", str(error))
        except Exception as error:
            messagebox.showerror(
                "Error", f"No se pudo guardar. ¿El nombre ya existe?\n{error}")

    def _eliminar(self):
        if self._id_seleccionado is None:
            messagebox.showinfo("Sin selección",
                                "Selecciona un usuario de la tabla.")
            return
        if self._id_seleccionado == self._app.usuario.id:
            messagebox.showwarning(
                "Acción no permitida",
                "No puedes eliminar la cuenta con la que estás conectado.")
            return
        if not messagebox.askyesno("Confirmar",
                                   "¿Eliminar el usuario seleccionado?"):
            return
        try:
            self._repo.eliminar(self._id_seleccionado)
            self._limpiar()
            self._recargar()
        except Exception as error:
            messagebox.showerror("Error", f"No se pudo eliminar:\n{error}")

    def _limpiar(self):
        self._id_seleccionado = None
        self._titulo_form.config(text="Nuevo usuario")
        self._campo_nombre.limpiar()
        self._campo_contrasena.limpiar()
        self._lista_nivel.limpiar()
        if self._tabla.selection():
            self._tabla.selection_remove(self._tabla.selection())
