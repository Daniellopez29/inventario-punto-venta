"""
Modelo Categoria.

Agrupa productos por tipo (ejemplo: Bebidas, Limpieza, Papelería).
"""


class Categoria:
    """Categoría a la que pertenecen los productos."""

    def __init__(self, nombre, descripcion="", id=None):
        self.id = id
        self.nombre = nombre
        self.descripcion = descripcion

    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
    def nombre(self, valor):
        if not valor or not valor.strip():
            raise ValueError("El nombre de la categoría no puede estar vacío.")
        self._nombre = valor.strip()

    @property
    def descripcion(self):
        return self._descripcion

    @descripcion.setter
    def descripcion(self, valor):
        self._descripcion = (valor or "").strip()

    def __str__(self):
        return self._nombre
