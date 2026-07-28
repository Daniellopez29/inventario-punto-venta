"""
Manejo de la conexión a la base de datos SQLite.

Se usa el patrón Singleton: existe una sola conexión compartida en toda la
aplicación. Esto es adecuado porque Tkinter trabaja en un solo hilo.
"""

import sqlite3

from config import RUTA_BD


class ConexionBD:
    """Provee una conexión única a la base de datos SQLite."""

    _instancia = None

    def __new__(cls):
        # Si aún no existe una instancia, se crea; si ya existe, se reutiliza.
        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
            cls._instancia._conexion = None
        return cls._instancia

    def obtener(self):
        """Devuelve la conexión activa, creándola si es necesario."""
        if self._conexion is None:
            self._conexion = sqlite3.connect(RUTA_BD)
            # row_factory permite acceder a columnas por nombre: fila["nombre"]
            self._conexion.row_factory = sqlite3.Row
            # Activar el respeto de claves foráneas (integridad referencial)
            self._conexion.execute("PRAGMA foreign_keys = ON;")
        return self._conexion

    def cerrar(self):
        """Cierra la conexión si estaba abierta."""
        if self._conexion is not None:
            self._conexion.close()
            self._conexion = None
