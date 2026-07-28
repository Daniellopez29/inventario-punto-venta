"""
Repositorio de Usuarios.

CRUD sobre la tabla 'usuarios' y la función de autenticación que se usa en
el inicio de sesión.
"""

from basedatos.conexion import ConexionBD
from modelos.usuario import Usuario


class UsuarioRepositorio:

    def __init__(self):
        self._conexion = ConexionBD().obtener()

    def _fila_a_modelo(self, fila):
        return Usuario(
            id=fila["id"],
            nombre=fila["nombre"],
            nivel=fila["nivel"],
            hash_contrasena=fila["contrasena"],
        )

    def listar(self):
        cursor = self._conexion.execute(
            "SELECT * FROM usuarios ORDER BY nombre;"
        )
        return [self._fila_a_modelo(f) for f in cursor.fetchall()]

    def obtener_por_nombre(self, nombre):
        cursor = self._conexion.execute(
            "SELECT * FROM usuarios WHERE nombre = ?;", (nombre,)
        )
        fila = cursor.fetchone()
        return self._fila_a_modelo(fila) if fila else None

    def autenticar(self, nombre, contrasena):
        """
        Verifica credenciales. Devuelve el Usuario si son correctas,
        o None si el usuario no existe o la contraseña no coincide.
        """
        usuario = self.obtener_por_nombre(nombre)
        if usuario and usuario.verificar_contrasena(contrasena):
            return usuario
        return None

    def crear(self, usuario):
        cursor = self._conexion.execute(
            "INSERT INTO usuarios (nombre, contrasena, nivel) VALUES (?, ?, ?);",
            (usuario.nombre, usuario.hash_contrasena, usuario.nivel),
        )
        self._conexion.commit()
        usuario.id = cursor.lastrowid
        return usuario

    def actualizar(self, usuario):
        """Actualiza nombre y nivel. La contraseña se cambia solo si viene."""
        if usuario.hash_contrasena:
            self._conexion.execute(
                "UPDATE usuarios SET nombre = ?, nivel = ?, contrasena = ? "
                "WHERE id = ?;",
                (usuario.nombre, usuario.nivel,
                 usuario.hash_contrasena, usuario.id),
            )
        else:
            self._conexion.execute(
                "UPDATE usuarios SET nombre = ?, nivel = ? WHERE id = ?;",
                (usuario.nombre, usuario.nivel, usuario.id),
            )
        self._conexion.commit()

    def eliminar(self, id_usuario):
        self._conexion.execute(
            "DELETE FROM usuarios WHERE id = ?;", (id_usuario,)
        )
        self._conexion.commit()
