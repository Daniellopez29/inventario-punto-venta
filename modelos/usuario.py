"""
Modelo Usuario.

Representa a una persona que usa el sistema. Gestiona el nivel de permiso
(administrador o vendedor) y el manejo seguro de la contraseña mediante hash.
"""

import hashlib

from config import NIVELES_VALIDOS, NIVEL_ADMIN


class Usuario:
    """Usuario del sistema con control de acceso por nivel."""

    def __init__(self, nombre, nivel, contrasena=None,
                 hash_contrasena=None, id=None):
        self.id = id
        self.nombre = nombre
        self.nivel = nivel  # usa el validador de la propiedad

        # La contraseña puede llegar en texto plano (usuario nuevo) o ya
        # como hash (cuando se lee desde la base de datos).
        if hash_contrasena is not None:
            self._hash_contrasena = hash_contrasena
        elif contrasena is not None:
            self._hash_contrasena = self.generar_hash(contrasena)
        else:
            self._hash_contrasena = None

    # --- Propiedades con validación (encapsulamiento) --------------------

    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
    def nombre(self, valor):
        if not valor or not valor.strip():
            raise ValueError("El nombre de usuario no puede estar vacío.")
        self._nombre = valor.strip()

    @property
    def nivel(self):
        return self._nivel

    @nivel.setter
    def nivel(self, valor):
        if valor not in NIVELES_VALIDOS:
            raise ValueError(
                f"Nivel inválido. Debe ser uno de: {NIVELES_VALIDOS}"
            )
        self._nivel = valor

    @property
    def hash_contrasena(self):
        return self._hash_contrasena

    # --- Métodos de negocio ---------------------------------------------

    @staticmethod
    def generar_hash(texto):
        """Convierte una contraseña en texto plano a hash SHA-256."""
        return hashlib.sha256(texto.encode("utf-8")).hexdigest()

    def verificar_contrasena(self, texto):
        """Compara una contraseña ingresada contra el hash guardado."""
        return self._hash_contrasena == self.generar_hash(texto)

    def es_administrador(self):
        return self._nivel == NIVEL_ADMIN

    def __str__(self):
        return f"{self._nombre} ({self._nivel})"
