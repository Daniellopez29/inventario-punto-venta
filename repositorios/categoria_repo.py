"""
Repositorio de Categorias.

Contiene las operaciones de alta, baja, cambio y consulta (CRUD) sobre la
tabla 'categorias'. Los modelos no acceden a la base de datos directamente;
lo hace esta capa. Así se separan responsabilidades (código limpio).
"""

from basedatos.conexion import ConexionBD
from modelos.categoria import Categoria


class CategoriaRepositorio:

    def __init__(self):
        self._conexion = ConexionBD().obtener()

    def _fila_a_modelo(self, fila):
        return Categoria(
            id=fila["id"],
            nombre=fila["nombre"],
            descripcion=fila["descripcion"] or "",
        )

    def listar(self):
        """Devuelve todas las categorías ordenadas por nombre."""
        cursor = self._conexion.execute(
            "SELECT * FROM categorias ORDER BY nombre;"
        )
        return [self._fila_a_modelo(f) for f in cursor.fetchall()]

    def obtener(self, id_categoria):
        cursor = self._conexion.execute(
            "SELECT * FROM categorias WHERE id = ?;", (id_categoria,)
        )
        fila = cursor.fetchone()
        return self._fila_a_modelo(fila) if fila else None

    def crear(self, categoria):
        cursor = self._conexion.execute(
            "INSERT INTO categorias (nombre, descripcion) VALUES (?, ?);",
            (categoria.nombre, categoria.descripcion),
        )
        self._conexion.commit()
        categoria.id = cursor.lastrowid
        return categoria

    def actualizar(self, categoria):
        self._conexion.execute(
            "UPDATE categorias SET nombre = ?, descripcion = ? WHERE id = ?;",
            (categoria.nombre, categoria.descripcion, categoria.id),
        )
        self._conexion.commit()

    def eliminar(self, id_categoria):
        self._conexion.execute(
            "DELETE FROM categorias WHERE id = ?;", (id_categoria,)
        )
        self._conexion.commit()
