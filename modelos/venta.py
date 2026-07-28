"""
Modelos Venta y DetalleVenta.

Una Venta representa una transacción completa en el punto de venta.
Cada DetalleVenta es una línea (un producto con su cantidad y subtotal)
dentro de esa venta. La relación es 1 a muchos (una venta, varios detalles).
"""


class DetalleVenta:
    """Línea individual de una venta: un producto con su cantidad."""

    def __init__(self, id_producto, cantidad, precio_unitario,
                 id=None, id_venta=None, nombre_producto=None):
        self.id = id
        self.id_venta = id_venta
        self.id_producto = id_producto
        self.cantidad = cantidad
        self.precio_unitario = float(precio_unitario)
        self.nombre_producto = nombre_producto

    @property
    def cantidad(self):
        return self._cantidad

    @cantidad.setter
    def cantidad(self, valor):
        valor = int(valor)
        if valor <= 0:
            raise ValueError("La cantidad debe ser mayor a 0.")
        self._cantidad = valor

    @property
    def subtotal(self):
        """El subtotal se calcula, no se guarda a mano: evita errores."""
        return self._cantidad * self.precio_unitario


class Venta:
    """Transacción de venta compuesta por uno o más detalles."""

    def __init__(self, id_usuario, fecha, hora, id=None):
        self.id = id
        self.id_usuario = id_usuario
        self.fecha = fecha
        self.hora = hora
        self._detalles = []

    @property
    def detalles(self):
        return self._detalles

    def agregar_detalle(self, detalle):
        """Añade una línea de producto a la venta."""
        self._detalles.append(detalle)

    @property
    def total(self):
        """El total es la suma de todos los subtotales de la venta."""
        return sum(d.subtotal for d in self._detalles)

    def esta_vacia(self):
        return len(self._detalles) == 0
