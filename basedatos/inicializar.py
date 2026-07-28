"""
Creación del esquema de la base de datos y carga de datos iniciales.

Este módulo se ejecuta al arrancar la aplicación. Crea las tablas si no
existen y registra un usuario administrador por defecto para poder entrar
la primera vez.
"""

import hashlib

from config import NIVEL_ADMIN, NIVEL_VENDEDOR
from basedatos.conexion import ConexionBD


# --- Definición de tablas -------------------------------------------------
# Se usan claves foráneas (FK) para mantener la integridad referencial.

TABLAS = {
    "categorias": """
        CREATE TABLE IF NOT EXISTS categorias (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre      TEXT NOT NULL UNIQUE,
            descripcion TEXT
        );
    """,
    "productos": """
        CREATE TABLE IF NOT EXISTS productos (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre       TEXT    NOT NULL,
            id_categoria INTEGER,
            precio       REAL    NOT NULL DEFAULT 0,
            stock_min    INTEGER NOT NULL DEFAULT 0,
            stock_act    INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (id_categoria) REFERENCES categorias (id)
        );
    """,
    "usuarios": """
        CREATE TABLE IF NOT EXISTS usuarios (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre      TEXT NOT NULL UNIQUE,
            contrasena  TEXT NOT NULL,
            nivel       TEXT NOT NULL
        );
    """,
    "ventas": """
        CREATE TABLE IF NOT EXISTS ventas (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha      TEXT NOT NULL,
            hora       TEXT NOT NULL,
            total      REAL NOT NULL DEFAULT 0,
            id_usuario INTEGER,
            FOREIGN KEY (id_usuario) REFERENCES usuarios (id)
        );
    """,
    "detalle_ventas": """
        CREATE TABLE IF NOT EXISTS detalle_ventas (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            id_venta    INTEGER NOT NULL,
            id_producto INTEGER NOT NULL,
            cantidad    INTEGER NOT NULL,
            subtotal    REAL    NOT NULL,
            FOREIGN KEY (id_venta)    REFERENCES ventas (id),
            FOREIGN KEY (id_producto) REFERENCES productos (id)
        );
    """,
    "movimientos": """
        CREATE TABLE IF NOT EXISTS movimientos (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha       TEXT    NOT NULL,
            tipo        TEXT    NOT NULL,
            cantidad    INTEGER NOT NULL,
            id_producto INTEGER NOT NULL,
            FOREIGN KEY (id_producto) REFERENCES productos (id)
        );
    """,
}


def _hash(texto):
    """Devuelve el hash SHA-256 de una contraseña en texto plano."""
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def crear_tablas():
    """Crea todas las tablas del sistema si no existen."""
    conexion = ConexionBD().obtener()
    cursor = conexion.cursor()
    for sentencia in TABLAS.values():
        cursor.execute(sentencia)
    conexion.commit()


def _crear_usuario_si_no_existe(nombre, contrasena, nivel):
    """Crea un usuario solo si aún no existe otro con ese nombre."""
    conexion = ConexionBD().obtener()
    cursor = conexion.cursor()
    cursor.execute("SELECT COUNT(*) FROM usuarios WHERE nombre = ?;", (nombre,))
    if cursor.fetchone()[0] == 0:
        cursor.execute(
            "INSERT INTO usuarios (nombre, contrasena, nivel) VALUES (?, ?, ?);",
            (nombre, _hash(contrasena), nivel),
        )
        conexion.commit()


def crear_usuarios_por_defecto():
    """
    Registra las cuentas iniciales si no existen todavía.
      Administrador -> usuario: admin     / contraseña: admin123
      Vendedor      -> usuario: vendedor  / contraseña: vendedor123
    Así se pueden probar ambos roles desde el primer arranque.
    """
    _crear_usuario_si_no_existe("admin", "admin123", NIVEL_ADMIN)
    _crear_usuario_si_no_existe("vendedor", "vendedor123", NIVEL_VENDEDOR)


def inicializar():
    """Punto de entrada: prepara la base de datos completa."""
    crear_tablas()
    crear_usuarios_por_defecto()
