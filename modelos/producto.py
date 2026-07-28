"""
Modelo Producto.

Representa un artículo del inventario. Guarda su precio, la existencia actual
(stock_act) y la existencia mínima (stock_min) para las alertas de
reabastecimiento.
"""


class Producto:
    """Producto del inventario."""

    def __init__(self, nombre, precio, stock_min=0, stock_act=0,
                 id_categoria=None, id=None, nombre_categoria=None):
        self.id = id
        self.nombre = nombre
        self.precio = precio
        self.stock_min = stock_min
        self.stock_act = stock_act
        self.id_categoria = id_categoria
        # Campo auxiliar para mostrar el nombre de la categoría en tablas.
        self.nombre_categoria = nombre_categoria

    # --- Propiedades con validación -------------------------------------

    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
    def nombre(self, valor):
        if not valor or not valor.strip():
            raise ValueError("El nombre del producto no puede estar vacío.")
        self._nombre = valor.strip()

    @property
    def precio(self):
        return self._precio

    @precio.setter
    def precio(self, valor):
        valor = float(valor)
        if valor < 0:
            raise ValueError("El precio no puede ser negativo.")
        self._precio = valor

    @property
    def stock_min(self):
        return self._stock_min

    @stock_min.setter
    def stock_min(self, valor):
        valor = int(valor)
        if valor < 0:
            raise ValueError("El stock mínimo no puede ser negativo.")
        self._stock_min = valor

    @property
    def stock_act(self):
        return self._stock_act

    @stock_act.setter
    def stock_act(self, valor):
        valor = int(valor)
        if valor < 0:
            raise ValueError("El stock actual no puede ser negativo.")
        self._stock_act = valor

    # --- Métodos de negocio ---------------------------------------------

    def necesita_reabastecer(self):
        """True si la existencia actual es menor al mínimo definido."""
        return self._stock_act < self._stock_min

    def hay_existencia(self, cantidad):
        """True si hay suficiente stock para vender la cantidad pedida."""
        return self._stock_act >= cantidad

    def __str__(self):
        return f"{self._nombre} (${self._precio:.2f})"
