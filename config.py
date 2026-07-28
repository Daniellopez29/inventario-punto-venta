"""
Configuración global del sistema.
Aquí se centralizan las rutas y constantes que usa toda la aplicación,
para no repetir valores "mágicos" por el código (código limpio).
"""

from pathlib import Path

# Carpeta raíz del proyecto (donde está este archivo)
RAIZ = Path(__file__).resolve().parent

# Ruta del archivo local de base de datos SQLite (.db)
RUTA_BD = RAIZ / "inventario.db"

# Niveles de usuario permitidos en el sistema
NIVEL_ADMIN = "administrador"
NIVEL_VENDEDOR = "vendedor"
NIVELES_VALIDOS = (NIVEL_ADMIN, NIVEL_VENDEDOR)

# Tipos de movimiento de inventario
MOVIMIENTO_ENTRADA = "entrada"
MOVIMIENTO_SALIDA = "salida"

# Nombre de la aplicación (se muestra en las ventanas)
NOMBRE_APP = "Sistema de Inventario y Punto de Venta"
