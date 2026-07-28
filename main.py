"""
Punto de entrada del sistema.

Ejecuta este archivo para iniciar la aplicación:
    python main.py

Flujo:
  1. Prepara la base de datos (crea tablas y las cuentas iniciales).
  2. Aplica el tema visual.
  3. Muestra el login y, al autenticar, carga la aplicación con el menú
     lateral correspondiente al rol del usuario.
"""

import tkinter as tk

from config import NOMBRE_APP
from basedatos.inicializar import inicializar
from interfaz import tema
from interfaz.login import PantallaLogin
from interfaz.aplicacion import Aplicacion


def main():
    # 1. Base de datos lista antes de abrir cualquier ventana.
    inicializar()

    # 2. Ventana principal y tema.
    raiz = tk.Tk()
    raiz.title(NOMBRE_APP)
    raiz.configure(bg=tema.FONDO)
    raiz.minsize(1000, 640)
    tema.configurar_estilo()
    tema.centrar(raiz, 1180, 720)

    # 3. Ciclo login -> aplicación -> cerrar sesión -> login.
    def mostrar_login():
        PantallaLogin(raiz, abrir_aplicacion)

    def abrir_aplicacion(usuario):
        Aplicacion(raiz, usuario, mostrar_login)

    mostrar_login()
    raiz.mainloop()


if __name__ == "__main__":
    main()
