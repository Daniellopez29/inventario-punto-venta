"""
Repositorio de Movimientos de inventario.

Registra entradas y salidas. Al registrar una ENTRADA (compra/reabasto),
también actualiza automáticamente el stock del producto. Las SALIDAS por
venta se manejan desde el repositorio de ventas para hacerlo en una sola
transacción.
"""

from datetime import date

from config import MOVIMIENTO_ENTRADA
from basedatos.conexion import ConexionBD
from modelos.movimiento import Movimiento


class MovimientoRepositorio:

    _SELECT = """
        SELECT m.*, p.nombre AS producto_nombre
        FROM movimientos m
        LEFT JOIN productos p ON m.id_producto = p.id
    """

    def __init__(self):
        self._conexion = ConexionBD().obtener()

    def _fila_a_modelo(self, fila):
        return Movimiento(
            id=fila["id"],
            tipo=fila["tipo"],
            cantidad=fila["cantidad"],
            id_producto=fila["id_producto"],
            fecha=fila["fecha"],
            nombre_producto=fila["producto_nombre"],
        )

    def listar(self):
        cursor = self._conexion.execute(
            self._SELECT + " ORDER BY m.fecha DESC, m.id DESC;"
        )
        return [self._fila_a_modelo(f) for f in cursor.fetchall()]

    def registrar_entrada(self, id_producto, cantidad):
        """
        Registra una entrada de mercancía y suma la cantidad al stock actual.
        Se hace en una transacción para no dejar datos inconsistentes.
        """
        fecha = date.today().isoformat()
        try:
            self._conexion.execute(
                "INSERT INTO movimientos (fecha, tipo, cantidad, id_producto) "
                "VALUES (?, ?, ?, ?);",
                (fecha, MOVIMIENTO_ENTRADA, cantidad, id_producto),
            )
            self._conexion.execute(
                "UPDATE productos SET stock_act = stock_act + ? WHERE id = ?;",
                (cantidad, id_producto),
            )
            self._conexion.commit()
        except Exception:
            self._conexion.rollback()
            raise
