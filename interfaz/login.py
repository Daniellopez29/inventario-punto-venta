"""
Pantalla de inicio de sesión.

Diseño de dos paneles: a la izquierda la identidad del sistema, a la derecha
el formulario. Al validar las credenciales entrega el usuario autenticado a
la aplicación principal.
"""

import tkinter as tk
from tkinter import messagebox

from config import NOMBRE_APP
from interfaz import tema, componentes
from repositorios.usuario_repo import UsuarioRepositorio


class PantallaLogin(tk.Frame):

    def __init__(self, padre, al_iniciar_sesion):
        super().__init__(padre, bg=tema.SUPERFICIE)
        self._al_iniciar_sesion = al_iniciar_sesion
        self._repo = UsuarioRepositorio()
        self._construir()

    def _construir(self):
        self.pack(fill="both", expand=True)

        # --- Panel izquierdo: identidad ---
        izquierda = tk.Frame(self, bg=tema.BARRA, width=380)
        izquierda.pack(side="left", fill="both")
        izquierda.pack_propagate(False)

        contenido = tk.Frame(izquierda, bg=tema.BARRA)
        contenido.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(contenido, text="◼", bg=tema.BARRA, fg=tema.ACENTO,
                 font=(tema.FAMILIA, 34)).pack(anchor="w")
        tk.Label(contenido, text="Inventario\ny Punto de Venta",
                 bg=tema.BARRA, fg=tema.TEXTO_CLARO, justify="left",
                 font=(tema.FAMILIA, 22, "bold")).pack(anchor="w", pady=(10, 0))
        tk.Label(contenido,
                 text="Control de existencias, ventas\ny análisis estadístico.",
                 bg=tema.BARRA, fg=tema.TEXTO_BARRA, justify="left",
                 font=tema.FUENTE_BASE).pack(anchor="w", pady=(14, 0))

        # Línea decorativa
        tk.Frame(contenido, bg=tema.ACENTO, height=3, width=60)\
            .pack(anchor="w", pady=(26, 0))

        # --- Panel derecho: formulario ---
        derecha = tk.Frame(self, bg=tema.SUPERFICIE)
        derecha.pack(side="right", fill="both", expand=True)

        formulario = tk.Frame(derecha, bg=tema.SUPERFICIE)
        formulario.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(formulario, text="Iniciar sesión", bg=tema.SUPERFICIE,
                 fg=tema.TEXTO, font=tema.FUENTE_TITULO).pack(anchor="w")
        tk.Label(formulario, text="Ingresa tus credenciales para continuar",
                 bg=tema.SUPERFICIE, fg=tema.TEXTO_SUAVE,
                 font=tema.FUENTE_BASE).pack(anchor="w", pady=(4, 24))

        self._campo_usuario = componentes.Campo(formulario, "USUARIO", ancho=30)
        self._campo_usuario.pack(fill="x", pady=(0, 14))

        self._campo_contrasena = componentes.Campo(
            formulario, "CONTRASEÑA", ancho=30, oculto=True)
        self._campo_contrasena.pack(fill="x", pady=(0, 22))

        componentes.Boton(formulario, "Entrar", self._intentar_login)\
            .pack(fill="x")

        # Ayuda con las cuentas de prueba.
        ayuda = tk.Frame(formulario, bg=tema.FONDO)
        ayuda.pack(fill="x", pady=(24, 0))
        tk.Label(ayuda, text="CUENTAS DE PRUEBA", bg=tema.FONDO,
                 fg=tema.TEXTO_SUAVE, font=(tema.FAMILIA, 8, "bold"))\
            .pack(anchor="w", padx=14, pady=(10, 4))
        for etiqueta, datos in (("Administrador", "admin / admin123"),
                                ("Vendedor", "vendedor / vendedor123")):
            fila = tk.Frame(ayuda, bg=tema.FONDO)
            fila.pack(fill="x", padx=14, pady=1)
            tk.Label(fila, text=etiqueta, bg=tema.FONDO, fg=tema.TEXTO_SUAVE,
                     font=tema.FUENTE_PEQUENA).pack(side="left")
            tk.Label(fila, text=datos, bg=tema.FONDO, fg=tema.TEXTO,
                     font=(tema.FAMILIA, 9, "bold")).pack(side="right")
        tk.Frame(ayuda, bg=tema.FONDO, height=10).pack()

        self.winfo_toplevel().bind("<Return>",
                                   lambda e: self._intentar_login())
        self._campo_usuario.entrada.focus()

    def _intentar_login(self):
        nombre = self._campo_usuario.obtener()
        contrasena = self._campo_contrasena.entrada.get()

        if not nombre or not contrasena:
            messagebox.showwarning("Campos vacíos",
                                   "Escribe tu usuario y contraseña.")
            return

        usuario = self._repo.autenticar(nombre, contrasena)
        if usuario is None:
            messagebox.showerror("Acceso denegado",
                                 "Usuario o contraseña incorrectos.")
            self._campo_contrasena.limpiar()
            return

        self.winfo_toplevel().unbind("<Return>")
        self.destroy()
        self._al_iniciar_sesion(usuario)
