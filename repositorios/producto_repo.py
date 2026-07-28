"""
Repositorio de Productos.

CRUD sobre la tabla 'productos', más consultas útiles como filtrar por
categoría y obtener los productos con existencia por debajo del mínimo
(alertas de reabastecimiento).
"""

from basedatos.conexion import ConexionBD
from modelos.producto import Producto


class ProductoRepositorio:

    # Consulta base que trae también el nombre de la categoría (JOIN).
    _SELECT = """
        SELECT p.*, c.nombre AS categoria_nombre
        FROM productos p
        LEFT JOIN categorias c ON p.id_categoria = c.id
    """

    def __init__(self):
        self._conexion = ConexionBD().obtener()

    def _fila_a_modelo(self, fila):
        return Producto(
            id=fila["id"],
            nombre=fila["nombre"],
            precio=fila["precio"],
            stock_min=fila["stock_min"],
            stock_act=fila["stock_act"],
            id_categoria=fila["id_categoria"],
            nombre_categoria=fila["categoria_nombre"],
        )

    def listar(self):
        cursor = self._conexion.execute(self._SELECT + " ORDER BY p.nombre;")
        return [self._fila_a_modelo(f) for f in cursor.fetchall()]

    def obtener(self, id_producto):
        cursor = self._conexion.execute(
            self._SELECT + " WHERE p.id = ?;", (id_producto,)
        )
        fila = cursor.fetchone()
        return self._fila_a_modelo(fila) if fila else None

    def filtrar_por_categoria(self, id_categoria):
        cursor = self._conexion.execute(
            self._SELECT + " WHERE p.id_categoria = ? ORDER BY p.nombre;",
            (id_categoria,),
        )
        return [self._fila_a_modelo(f) for f in cursor.fetchall()]

    def listar_bajo_minimo(self):
        """Productos cuya existencia actual está por debajo del mínimo."""
        cursor = self._conexion.execute(
            self._SELECT + " WHERE p.stock_act < p.stock_min ORDER BY p.nombre;"
        )
        return [self._fila_a_modelo(f) for f in cursor.fetchall()]

    def crear(self, producto):
        cursor = self._conexion.execute(
            """INSERT INTO productos
               (nombre, id_categoria, precio, stock_min, stock_act)
               VALUES (?, ?, ?, ?, ?);""",
            (producto.nombre, producto.id_categoria, producto.precio,
             producto.stock_min, producto.stock_act),
        )
        self._conexion.commit()
        producto.id = cursor.lastrowid
        return producto

    def actualizar(self, producto):
        self._conexion.execute(
            """UPDATE productos
               SET nombre = ?, id_categoria = ?, precio = ?,
                   stock_min = ?, stock_act = ?
               WHERE id = ?;""",
            (producto.nombre, producto.id_categoria, producto.precio,
             producto.stock_min, producto.stock_act, producto.id),
        )
        self._conexion.commit()

    def eliminar(self, id_producto):
        self._conexion.execute(
            "DELETE FROM productos WHERE id = ?;", (id_producto,)
        )
        self._conexion.commit()
