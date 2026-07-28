"""
Repositorio de Ventas.

Es el más importante del punto de venta. Al registrar una venta ejecuta,
dentro de UNA sola transacción:
  1. Inserta la venta (cabecera).
  2. Inserta cada detalle (línea de producto).
  3. Descuenta el stock de cada producto vendido.
  4. Registra el movimiento de salida correspondiente.

Si algo falla, se revierte todo (rollback) para no dejar el inventario
descuadrado. Así se garantiza la integridad de los datos.
"""

from config import MOVIMIENTO_SALIDA
from basedatos.conexion import ConexionBD


class VentaRepositorio:

    def __init__(self):
        self._conexion = ConexionBD().obtener()

    def registrar_venta(self, venta):
        """
        Guarda una venta completa. 'venta' es un objeto Venta con sus
        detalles ya cargados. Devuelve el id de la venta creada.
        """
        if venta.esta_vacia():
            raise ValueError("No se puede registrar una venta sin productos.")

        try:
            # 1. Cabecera de la venta
            cursor = self._conexion.execute(
                "INSERT INTO ventas (fecha, hora, total, id_usuario) "
                "VALUES (?, ?, ?, ?);",
                (venta.fecha, venta.hora, venta.total, venta.id_usuario),
            )
            id_venta = cursor.lastrowid

            # 2, 3 y 4: por cada línea, detalle + descuento de stock + salida
            for detalle in venta.detalles:
                # Verificación de existencia: la base de datos no debe
                # permitir que el stock quede en negativo, aunque la
                # interfaz ya haya validado antes.
                fila = self._conexion.execute(
                    "SELECT nombre, stock_act FROM productos WHERE id = ?;",
                    (detalle.id_producto,),
                ).fetchone()
                if fila is None:
                    raise ValueError("El producto ya no existe en el catálogo.")
                if fila["stock_act"] < detalle.cantidad:
                    raise ValueError(
                        f"Existencia insuficiente de '{fila['nombre']}': "
                        f"hay {fila['stock_act']} y se piden "
                        f"{detalle.cantidad}."
                    )

                self._conexion.execute(
                    "INSERT INTO detalle_ventas "
                    "(id_venta, id_producto, cantidad, subtotal) "
                    "VALUES (?, ?, ?, ?);",
                    (id_venta, detalle.id_producto,
                     detalle.cantidad, detalle.subtotal),
                )
                self._conexion.execute(
                    "UPDATE productos SET stock_act = stock_act - ? "
                    "WHERE id = ?;",
                    (detalle.cantidad, detalle.id_producto),
                )
                self._conexion.execute(
                    "INSERT INTO movimientos "
                    "(fecha, tipo, cantidad, id_producto) VALUES (?, ?, ?, ?);",
                    (venta.fecha, MOVIMIENTO_SALIDA,
                     detalle.cantidad, detalle.id_producto),
                )

            self._conexion.commit()
            return id_venta

        except Exception:
            self._conexion.rollback()
            raise

    def listar(self, fecha_desde=None, fecha_hasta=None, id_usuario=None):
        """Lista ventas con filtros opcionales por fecha y por usuario."""
        consulta = """
            SELECT v.*, u.nombre AS usuario_nombre
            FROM ventas v
            LEFT JOIN usuarios u ON v.id_usuario = u.id
            WHERE 1 = 1
        """
        parametros = []
        if fecha_desde:
            consulta += " AND v.fecha >= ?"
            parametros.append(fecha_desde)
        if fecha_hasta:
            consulta += " AND v.fecha <= ?"
            parametros.append(fecha_hasta)
        if id_usuario:
            consulta += " AND v.id_usuario = ?"
            parametros.append(id_usuario)
        consulta += " ORDER BY v.fecha DESC, v.hora DESC;"

        cursor = self._conexion.execute(consulta, parametros)
        return cursor.fetchall()

    def detalles_de_venta(self, id_venta):
        """Devuelve las líneas de una venta específica."""
        cursor = self._conexion.execute(
            """SELECT d.*, p.nombre AS producto_nombre
               FROM detalle_ventas d
               LEFT JOIN productos p ON d.id_producto = p.id
               WHERE d.id_venta = ?;""",
            (id_venta,),
        )
        return cursor.fetchall()
