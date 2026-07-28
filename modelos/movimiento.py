"""
Modelo Movimiento.

Registra cada entrada o salida de un producto del inventario. Sirve como
historial para auditar cómo cambió la existencia con el tiempo.
"""

from config import MOVIMIENTO_ENTRADA, MOVIMIENTO_SALIDA


class Movimiento:
    """Entrada o salida de existencia de un producto."""

    TIPOS_VALIDOS = (MOVIMIENTO_ENTRADA, MOVIMIENTO_SALIDA)

    def __init__(self, tipo, cantidad, id_producto, fecha, id=None,
                 nombre_producto=None):
        self.id = id
        self.tipo = tipo
        self.cantidad = cantidad
        self.id_producto = id_producto
        self.fecha = fecha
        self.nombre_producto = nombre_producto

    @property
    def tipo(self):
        return self._tipo

    @tipo.setter
    def tipo(self, valor):
        if valor not in self.TIPOS_VALIDOS:
            raise ValueError(
                f"Tipo de movimiento inválido. Debe ser: {self.TIPOS_VALIDOS}"
            )
        self._tipo = valor

    @property
    def cantidad(self):
        return self._cantidad

    @cantidad.setter
    def cantidad(self, valor):
        valor = int(valor)
        if valor <= 0:
            raise ValueError("La cantidad del movimiento debe ser mayor a 0.")
        self._cantidad = valor

    def __str__(self):
        return f"{self.fecha} - {self._tipo} - {self._cantidad}"
