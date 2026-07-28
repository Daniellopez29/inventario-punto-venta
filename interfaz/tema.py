"""
Sistema de diseño de la aplicación.

Centraliza colores, tipografías y estilos. Toda la interfaz toma sus valores
de aquí, así el look es consistente y se puede cambiar desde un solo lugar.
"""

import tkinter as tk
from tkinter import ttk


# --- Paleta de colores -----------------------------------------------------

# Superficies
FONDO = "#F1F5F9"          # fondo general de la app
SUPERFICIE = "#FFFFFF"     # tarjetas y paneles
BARRA = "#0F172A"          # menú lateral (azul muy oscuro)
BARRA_HOVER = "#1E293B"    # ítem del menú al pasar el mouse
BARRA_ACTIVO = "#4F46E5"   # ítem seleccionado

# Texto
TEXTO = "#0F172A"          # texto principal
TEXTO_SUAVE = "#64748B"    # texto secundario
TEXTO_CLARO = "#FFFFFF"
TEXTO_BARRA = "#94A3B8"    # texto del menú lateral

# Acentos
ACENTO = "#4F46E5"         # indigo, color principal de acción
ACENTO_HOVER = "#4338CA"
EXITO = "#059669"
EXITO_SUAVE = "#D1FAE5"
PELIGRO = "#DC2626"
PELIGRO_HOVER = "#B91C1C"
PELIGRO_SUAVE = "#FEE2E2"
ALERTA = "#D97706"
ALERTA_SUAVE = "#FEF3C7"
INFO_SUAVE = "#E0E7FF"

# Bordes y separadores
BORDE = "#E2E8F0"
BORDE_FUERTE = "#CBD5E1"


# --- Tipografía ------------------------------------------------------------
# Segoe UI está en Windows; si no existe, Tk usa una alternativa automática.

FAMILIA = "Segoe UI"

FUENTE_TITULO = (FAMILIA, 20, "bold")
FUENTE_SUBTITULO = (FAMILIA, 14, "bold")
FUENTE_SECCION = (FAMILIA, 11, "bold")
FUENTE_BASE = (FAMILIA, 10)
FUENTE_MEDIA = (FAMILIA, 10, "bold")
FUENTE_PEQUENA = (FAMILIA, 9)
FUENTE_CIFRA = (FAMILIA, 24, "bold")
FUENTE_LOGO = (FAMILIA, 13, "bold")


def configurar_estilo():
    """Aplica el estilo moderno a los widgets ttk. Se llama una sola vez."""
    estilo = ttk.Style()
    try:
        estilo.theme_use("clam")
    except tk.TclError:
        pass

    # --- Tablas (Treeview) ---
    estilo.configure(
        "Moderno.Treeview",
        background=SUPERFICIE,
        fieldbackground=SUPERFICIE,
        foreground=TEXTO,
        rowheight=38,
        font=FUENTE_BASE,
        borderwidth=0,
        relief="flat",
    )
    estilo.configure(
        "Moderno.Treeview.Heading",
        background=FONDO,
        foreground=TEXTO_SUAVE,
        font=(FAMILIA, 9, "bold"),
        relief="flat",
        padding=(10, 10),
    )
    estilo.map(
        "Moderno.Treeview.Heading",
        background=[("active", BORDE)],
    )
    estilo.map(
        "Moderno.Treeview",
        background=[("selected", INFO_SUAVE)],
        foreground=[("selected", TEXTO)],
    )
    # Quitar el borde que clam dibuja alrededor de la tabla.
    estilo.layout("Moderno.Treeview", [
        ("Moderno.Treeview.treearea", {"sticky": "nswe"})
    ])

    # --- Campos de texto ---
    estilo.configure(
        "Moderno.TEntry",
        fieldbackground=SUPERFICIE,
        bordercolor=BORDE_FUERTE,
        lightcolor=BORDE_FUERTE,
        darkcolor=BORDE_FUERTE,
        borderwidth=1,
        relief="flat",
        padding=8,
        font=FUENTE_BASE,
    )
    estilo.map(
        "Moderno.TEntry",
        bordercolor=[("focus", ACENTO)],
        lightcolor=[("focus", ACENTO)],
        darkcolor=[("focus", ACENTO)],
    )

    # --- Listas desplegables ---
    estilo.configure(
        "Moderno.TCombobox",
        fieldbackground=SUPERFICIE,
        background=SUPERFICIE,
        bordercolor=BORDE_FUERTE,
        lightcolor=BORDE_FUERTE,
        darkcolor=BORDE_FUERTE,
        arrowcolor=TEXTO_SUAVE,
        borderwidth=1,
        padding=6,
        font=FUENTE_BASE,
    )
    estilo.map(
        "Moderno.TCombobox",
        bordercolor=[("focus", ACENTO)],
        fieldbackground=[("readonly", SUPERFICIE)],
    )

    # --- Pestañas ---
    estilo.configure("Moderno.TNotebook", background=FONDO, borderwidth=0)
    estilo.configure(
        "Moderno.TNotebook.Tab",
        background=FONDO,
        foreground=TEXTO_SUAVE,
        font=FUENTE_MEDIA,
        padding=(18, 10),
        borderwidth=0,
    )
    estilo.map(
        "Moderno.TNotebook.Tab",
        background=[("selected", SUPERFICIE)],
        foreground=[("selected", ACENTO)],
    )

    # --- Barras de desplazamiento ---
    estilo.configure(
        "Moderno.Vertical.TScrollbar",
        background=BORDE_FUERTE,
        troughcolor=FONDO,
        bordercolor=FONDO,
        arrowcolor=TEXTO_SUAVE,
        borderwidth=0,
        relief="flat",
    )

    return estilo


def centrar(ventana, ancho, alto):
    """Centra una ventana en la pantalla."""
    ventana.update_idletasks()
    x = (ventana.winfo_screenwidth() // 2) - (ancho // 2)
    y = (ventana.winfo_screenheight() // 2) - (alto // 2)
    ventana.geometry(f"{ancho}x{alto}+{x}+{y}")
