"""
Armazón principal de la aplicación.

En vez de abrir muchas ventanas sueltas, la aplicación usa una sola ventana
dividida en dos: un menú lateral fijo y un área de contenido que cambia
según la opción elegida.

El menú se arma dinámicamente según el rol del usuario: el vendedor solo ve
las opciones que le corresponden.
"""

import tkinter as tk

from config import NOMBRE_APP
from interfaz import tema
from interfaz.vistas.inicio import VistaInicio
from interfaz.vistas.punto_venta import VistaPuntoVenta
from interfaz.vistas.productos import VistaProductos
from interfaz.vistas.categorias import VistaCategorias
from interfaz.vistas.movimientos import VistaMovimientos
from interfaz.vistas.usuarios import VistaUsuarios
from interfaz.vistas.reportes import VistaReportes


class ItemMenu(tk.Frame):
    """Opción del menú lateral, con estado activo y efecto al pasar el mouse."""

    def __init__(self, padre, texto, comando):
        super().__init__(padre, bg=tema.BARRA, cursor="hand2")
        self._comando = comando
        self._activo = False

        # Barra indicadora del ítem seleccionado.
        self._indicador = tk.Frame(self, bg=tema.BARRA, width=3)
        self._indicador.pack(side="left", fill="y")

        self._etiqueta = tk.Label(
            self, text=texto, bg=tema.BARRA, fg=tema.TEXTO_BARRA,
            font=tema.FUENTE_BASE, anchor="w", padx=18, pady=11,
        )
        self._etiqueta.pack(side="left", fill="x", expand=True)

        for widget in (self, self._etiqueta):
            widget.bind("<Button-1>", lambda e: self._comando())
            widget.bind("<Enter>", self._al_entrar)
            widget.bind("<Leave>", self._al_salir)

    def _al_entrar(self, evento=None):
        if not self._activo:
            self._etiqueta.config(bg=tema.BARRA_HOVER, fg=tema.TEXTO_CLARO)
            self.config(bg=tema.BARRA_HOVER)

    def _al_salir(self, evento=None):
        if not self._activo:
            self._etiqueta.config(bg=tema.BARRA, fg=tema.TEXTO_BARRA)
            self.config(bg=tema.BARRA)

    def marcar_activo(self, activo):
        self._activo = activo
        if activo:
            self.config(bg=tema.BARRA_HOVER)
            self._etiqueta.config(bg=tema.BARRA_HOVER, fg=tema.TEXTO_CLARO,
                                  font=tema.FUENTE_MEDIA)
            self._indicador.config(bg=tema.BARRA_ACTIVO)
        else:
            self.config(bg=tema.BARRA)
            self._etiqueta.config(bg=tema.BARRA, fg=tema.TEXTO_BARRA,
                                  font=tema.FUENTE_BASE)
            self._indicador.config(bg=tema.BARRA)


class Aplicacion(tk.Frame):

    def __init__(self, padre, usuario, al_cerrar_sesion):
        super().__init__(padre, bg=tema.FONDO)
        self.usuario = usuario
        self._al_cerrar_sesion = al_cerrar_sesion
        self._items = {}
        self._vista_actual = None

        self.pack(fill="both", expand=True)
        self._construir()
        self._mostrar("inicio")

    # --- Construcción del armazón ---------------------------------------

    def _construir(self):
        self._construir_menu()

        # Área de contenido, con margen generoso alrededor.
        self._contenido = tk.Frame(self, bg=tema.FONDO)
        self._contenido.pack(side="right", fill="both", expand=True,
                             padx=28, pady=24)

    def _construir_menu(self):
        barra = tk.Frame(self, bg=tema.BARRA, width=228)
        barra.pack(side="left", fill="y")
        barra.pack_propagate(False)

        # Logotipo
        cabecera = tk.Frame(barra, bg=tema.BARRA)
        cabecera.pack(fill="x", pady=(24, 22), padx=18)
        tk.Label(cabecera, text="◼  INVENTARIO", bg=tema.BARRA,
                 fg=tema.TEXTO_CLARO, font=tema.FUENTE_LOGO).pack(anchor="w")
        tk.Label(cabecera, text="Punto de venta", bg=tema.BARRA,
                 fg=tema.TEXTO_BARRA, font=tema.FUENTE_PEQUENA)\
            .pack(anchor="w")

        # Opciones: (clave, texto, solo_administrador)
        opciones = [
            ("inicio", "Inicio", False),
            ("pos", "Punto de venta", False),
            ("productos", "Inventario", False),
            ("categorias", "Categorías", True),
            ("movimientos", "Entradas", True),
            ("usuarios", "Usuarios", True),
            ("reportes", "Reportes", True),
        ]

        es_admin = self.usuario.es_administrador()
        for clave, texto, solo_admin in opciones:
            if solo_admin and not es_admin:
                continue
            item = ItemMenu(barra, texto,
                            lambda c=clave: self._mostrar(c))
            item.pack(fill="x")
            self._items[clave] = item

        # Pie: usuario conectado y cierre de sesión.
        pie = tk.Frame(barra, bg=tema.BARRA)
        pie.pack(side="bottom", fill="x", pady=18, padx=18)

        tk.Frame(pie, bg=tema.BARRA_HOVER, height=1).pack(fill="x",
                                                          pady=(0, 14))
        tk.Label(pie, text=self.usuario.nombre, bg=tema.BARRA,
                 fg=tema.TEXTO_CLARO, font=tema.FUENTE_MEDIA).pack(anchor="w")
        tk.Label(pie, text=self.usuario.nivel.capitalize(), bg=tema.BARRA,
                 fg=tema.TEXTO_BARRA, font=tema.FUENTE_PEQUENA)\
            .pack(anchor="w")

        salir = tk.Label(pie, text="Cerrar sesión", bg=tema.BARRA,
                         fg=tema.TEXTO_BARRA, font=tema.FUENTE_PEQUENA,
                         cursor="hand2")
        salir.pack(anchor="w", pady=(12, 0))
        salir.bind("<Button-1>", lambda e: self._cerrar_sesion())
        salir.bind("<Enter>", lambda e: salir.config(fg=tema.PELIGRO))
        salir.bind("<Leave>", lambda e: salir.config(fg=tema.TEXTO_BARRA))

    # --- Navegación ------------------------------------------------------

    def _mostrar(self, clave):
        """Reemplaza la vista actual por la solicitada."""
        vistas = {
            "inicio": VistaInicio,
            "pos": VistaPuntoVenta,
            "productos": VistaProductos,
            "categorias": VistaCategorias,
            "movimientos": VistaMovimientos,
            "usuarios": VistaUsuarios,
            "reportes": VistaReportes,
        }
        clase = vistas.get(clave)
        if clase is None:
            return

        if self._vista_actual is not None:
            self._vista_actual.destroy()

        for c, item in self._items.items():
            item.marcar_activo(c == clave)

        self._vista_actual = clase(self._contenido, self)
        self._vista_actual.pack(fill="both", expand=True)

    def ir_a(self, clave):
        """Permite que una vista navegue hacia otra."""
        self._mostrar(clave)

    def _cerrar_sesion(self):
        self.destroy()
        self._al_cerrar_sesion()
