"""
Componentes visuales reutilizables.

Widgets propios construidos sobre Tkinter para lograr un aspecto moderno
(botones planos con efecto al pasar el mouse, tarjetas, campos con etiqueta).
Al reutilizarlos, toda la aplicación se ve igual y el código no se repite.
"""

import tkinter as tk
from tkinter import ttk

from interfaz import tema


class Boton(tk.Frame):
    """
    Botón plano con efecto hover. Se construye con Frame + Label porque
    permite un control total del color, cosa que el Button estándar no da.

    Variantes: 'primario', 'secundario', 'peligro', 'exito'.
    """

    ESTILOS = {
        "primario": (tema.ACENTO, tema.ACENTO_HOVER, tema.TEXTO_CLARO),
        "peligro": (tema.PELIGRO, tema.PELIGRO_HOVER, tema.TEXTO_CLARO),
        "exito": (tema.EXITO, "#047857", tema.TEXTO_CLARO),
        "secundario": (tema.SUPERFICIE, tema.FONDO, tema.TEXTO),
    }

    def __init__(self, padre, texto, comando=None, variante="primario",
                 ancho_min=0, **kwargs):
        fondo, hover, color_texto = self.ESTILOS.get(
            variante, self.ESTILOS["primario"])

        borde = tema.BORDE_FUERTE if variante == "secundario" else fondo
        super().__init__(padre, bg=borde, highlightthickness=0, bd=0, **kwargs)

        self._fondo = fondo
        self._hover = hover
        self._comando = comando

        self._interior = tk.Frame(self, bg=fondo)
        self._interior.pack(padx=1, pady=1, fill="both", expand=True)

        self._etiqueta = tk.Label(
            self._interior, text=texto, bg=fondo, fg=color_texto,
            font=tema.FUENTE_MEDIA, cursor="hand2", padx=18, pady=9,
        )
        if ancho_min:
            self._etiqueta.config(width=ancho_min)
        self._etiqueta.pack(fill="both", expand=True)

        for widget in (self, self._interior, self._etiqueta):
            widget.bind("<Button-1>", self._al_hacer_clic)
            widget.bind("<Enter>", self._al_entrar)
            widget.bind("<Leave>", self._al_salir)

    def _al_hacer_clic(self, evento=None):
        if self._comando:
            self._comando()

    def _al_entrar(self, evento=None):
        self._interior.config(bg=self._hover)
        self._etiqueta.config(bg=self._hover)

    def _al_salir(self, evento=None):
        self._interior.config(bg=self._fondo)
        self._etiqueta.config(bg=self._fondo)


class Tarjeta(tk.Frame):
    """Panel blanco con borde suave, usado como contenedor de contenido."""

    def __init__(self, padre, **kwargs):
        super().__init__(padre, bg=tema.BORDE, bd=0, highlightthickness=0)
        self.interior = tk.Frame(self, bg=tema.SUPERFICIE, **kwargs)
        self.interior.pack(padx=1, pady=1, fill="both", expand=True)


class TarjetaIndicador(tk.Frame):
    """
    Tarjeta pequeña con una cifra grande y su etiqueta.
    Se usa en el panel de inicio para mostrar los datos clave del negocio.
    """

    def __init__(self, padre, titulo, valor, color=None, nota=""):
        super().__init__(padre, bg=tema.BORDE)
        color = color or tema.TEXTO

        interior = tk.Frame(self, bg=tema.SUPERFICIE)
        interior.pack(padx=1, pady=1, fill="both", expand=True)

        contenido = tk.Frame(interior, bg=tema.SUPERFICIE)
        contenido.pack(fill="both", expand=True, padx=20, pady=18)

        tk.Label(contenido, text=titulo.upper(), bg=tema.SUPERFICIE,
                 fg=tema.TEXTO_SUAVE, font=(tema.FAMILIA, 8, "bold"))\
            .pack(anchor="w")
        self._valor = tk.Label(contenido, text=valor, bg=tema.SUPERFICIE,
                               fg=color, font=tema.FUENTE_CIFRA)
        self._valor.pack(anchor="w", pady=(6, 0))
        if nota:
            tk.Label(contenido, text=nota, bg=tema.SUPERFICIE,
                     fg=tema.TEXTO_SUAVE, font=tema.FUENTE_PEQUENA)\
                .pack(anchor="w")

    def actualizar(self, valor):
        self._valor.config(text=valor)


class Campo(tk.Frame):
    """Etiqueta + campo de texto, apilados verticalmente."""

    def __init__(self, padre, etiqueta, ancho=24, oculto=False,
                 fondo=tema.SUPERFICIE):
        super().__init__(padre, bg=fondo)
        tk.Label(self, text=etiqueta, bg=fondo, fg=tema.TEXTO_SUAVE,
                 font=tema.FUENTE_PEQUENA).pack(anchor="w", pady=(0, 4))
        self.entrada = ttk.Entry(self, width=ancho, style="Moderno.TEntry",
                                 show="*" if oculto else "")
        self.entrada.pack(fill="x")

    def obtener(self):
        return self.entrada.get().strip()

    def asignar(self, valor):
        self.entrada.delete(0, tk.END)
        self.entrada.insert(0, valor)

    def limpiar(self):
        self.entrada.delete(0, tk.END)


class CampoLista(tk.Frame):
    """Etiqueta + lista desplegable (Combobox)."""

    def __init__(self, padre, etiqueta, valores=(), ancho=22,
                 fondo=tema.SUPERFICIE):
        super().__init__(padre, bg=fondo)
        tk.Label(self, text=etiqueta, bg=fondo, fg=tema.TEXTO_SUAVE,
                 font=tema.FUENTE_PEQUENA).pack(anchor="w", pady=(0, 4))
        self.combo = ttk.Combobox(self, width=ancho, state="readonly",
                                  values=list(valores),
                                  style="Moderno.TCombobox")
        self.combo.pack(fill="x")

    def obtener(self):
        return self.combo.get()

    def asignar(self, valor):
        self.combo.set(valor)

    def opciones(self, valores):
        self.combo["values"] = list(valores)

    def limpiar(self):
        self.combo.set("")


def encabezado_vista(padre, titulo, descripcion=""):
    """Título y descripción que encabezan cada sección de la aplicación."""
    marco = tk.Frame(padre, bg=tema.FONDO)
    marco.pack(fill="x", pady=(0, 18))
    tk.Label(marco, text=titulo, bg=tema.FONDO, fg=tema.TEXTO,
             font=tema.FUENTE_TITULO).pack(anchor="w")
    if descripcion:
        tk.Label(marco, text=descripcion, bg=tema.FONDO, fg=tema.TEXTO_SUAVE,
                 font=tema.FUENTE_BASE).pack(anchor="w", pady=(2, 0))
    return marco


def crear_tabla(padre, columnas, alturas=None, altura=12):
    """
    Crea una tabla (Treeview) ya estilizada y con barra de desplazamiento.
    'columnas' es una lista de tuplas (clave, titulo, ancho, alineacion).
    Devuelve (contenedor, tabla).
    """
    contenedor = tk.Frame(padre, bg=tema.SUPERFICIE)

    claves = [c[0] for c in columnas]
    tabla = ttk.Treeview(contenedor, columns=claves, show="headings",
                         height=altura, style="Moderno.Treeview")
    for clave, titulo, ancho, alineacion in columnas:
        tabla.heading(clave, text=titulo.upper())
        tabla.column(clave, width=ancho, anchor=alineacion)

    # Filas alternadas y estados de color.
    tabla.tag_configure("par", background=tema.SUPERFICIE)
    tabla.tag_configure("impar", background="#FAFBFC")
    tabla.tag_configure("alerta", background=tema.PELIGRO_SUAVE,
                        foreground="#7F1D1D")
    tabla.tag_configure("entrada", background=tema.EXITO_SUAVE,
                        foreground="#065F46")
    tabla.tag_configure("salida", background=tema.ALERTA_SUAVE,
                        foreground="#78350F")

    scroll = ttk.Scrollbar(contenedor, orient="vertical", command=tabla.yview,
                           style="Moderno.Vertical.TScrollbar")
    tabla.configure(yscrollcommand=scroll.set)

    tabla.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")
    return contenedor, tabla


def etiqueta_estado(padre, texto, tipo="info"):
    """Pequeña 'píldora' de color para mostrar un estado."""
    colores = {
        "exito": (tema.EXITO_SUAVE, "#065F46"),
        "alerta": (tema.ALERTA_SUAVE, "#78350F"),
        "peligro": (tema.PELIGRO_SUAVE, "#7F1D1D"),
        "info": (tema.INFO_SUAVE, "#3730A3"),
    }
    fondo, color = colores.get(tipo, colores["info"])
    return tk.Label(padre, text=texto, bg=fondo, fg=color,
                    font=(tema.FAMILIA, 8, "bold"), padx=10, pady=3)
