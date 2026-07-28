"""
Carga de datos de ejemplo.

Llena la base de datos con categorías, productos y un historial de ventas
para poder probar el sistema y mostrar las estadísticas con información
real. Ejecutar desde la raíz del proyecto:

    python datos_ejemplo.py

Si la base ya tiene productos, el script no hace nada (para no duplicar).
Para empezar de cero, borra el archivo inventario.db y vuelve a ejecutarlo.
"""

import random
from datetime import date, timedelta

from basedatos.inicializar import inicializar
from modelos.categoria import Categoria
from modelos.producto import Producto
from modelos.usuario import Usuario
from modelos.venta import Venta, DetalleVenta
from repositorios.categoria_repo import CategoriaRepositorio
from repositorios.movimiento_repo import MovimientoRepositorio
from repositorios.producto_repo import ProductoRepositorio
from repositorios.usuario_repo import UsuarioRepositorio
from repositorios.venta_repo import VentaRepositorio


# Categorías iniciales: (nombre, descripción)
CATEGORIAS = [
    ("Bebidas", "Refrescos, aguas, jugos y bebidas calientes"),
    ("Botanas", "Frituras, galletas, dulces y chocolates"),
    ("Abarrotes", "Productos básicos de despensa"),
    ("Limpieza", "Artículos de aseo para el hogar"),
    ("Papelería", "Útiles escolares y de oficina"),
]

# Productos: (nombre, precio, stock_min, stock_inicial, categoría)
PRODUCTOS = [
    ("Agua natural 600 ml", 12.00, 20, 96, "Bebidas"),
    ("Refresco de cola 600 ml", 20.00, 15, 72, "Bebidas"),
    ("Jugo de naranja 1 L", 28.50, 10, 24, "Bebidas"),
    ("Café soluble 200 g", 89.00, 6, 18, "Bebidas"),
    ("Papas fritas 45 g", 18.00, 20, 60, "Botanas"),
    ("Galletas surtidas 120 g", 22.50, 12, 40, "Botanas"),
    ("Chocolate en barra 40 g", 15.00, 25, 55, "Botanas"),
    ("Cacahuates salados 100 g", 16.50, 15, 38, "Botanas"),
    ("Arroz 1 kg", 32.00, 10, 30, "Abarrotes"),
    ("Frijol negro 1 kg", 38.50, 10, 26, "Abarrotes"),
    ("Aceite vegetal 1 L", 45.00, 8, 20, "Abarrotes"),
    ("Azúcar estándar 1 kg", 28.00, 10, 25, "Abarrotes"),
    ("Jabón líquido para trastes 1 L", 45.00, 8, 16, "Limpieza"),
    ("Cloro 950 ml", 32.00, 10, 22, "Limpieza"),
    ("Papel higiénico 4 rollos", 42.00, 12, 30, "Limpieza"),
    ("Cuaderno profesional 100 h", 38.00, 10, 28, "Papelería"),
    ("Bolígrafo negro", 8.50, 30, 90, "Papelería"),
    ("Lápiz del número 2", 6.00, 30, 75, "Papelería"),
]

# Peso de cada producto en las ventas: los primeros son los más populares.
DIAS_DE_HISTORIAL = 24


def cargar():
    inicializar()

    repo_cat = CategoriaRepositorio()
    repo_prod = ProductoRepositorio()
    repo_usr = UsuarioRepositorio()
    repo_venta = VentaRepositorio()
    repo_mov = MovimientoRepositorio()

    if repo_prod.listar():
        print("La base de datos ya tiene productos. No se cargó nada.")
        print("Para empezar de cero, borra inventario.db y vuelve a correr.")
        return

    random.seed(2024)  # resultados reproducibles

    # --- Categorías ---
    for nombre, descripcion in CATEGORIAS:
        repo_cat.crear(Categoria(nombre, descripcion))
    mapa_cat = {c.nombre: c.id for c in repo_cat.listar()}
    print(f"Categorías creadas: {len(mapa_cat)}")

    # --- Usuario vendedor extra (para que las ventas tengan dos cajeros) ---
    if not repo_usr.obtener_por_nombre("laura"):
        repo_usr.crear(Usuario(nombre="laura", nivel="vendedor",
                               contrasena="laura123"))

    usuarios = repo_usr.listar()
    ids_usuarios = [u.id for u in usuarios]

    # --- Productos ---
    for nombre, precio, minimo, inicial, categoria in PRODUCTOS:
        repo_prod.crear(Producto(
            nombre=nombre, precio=precio, stock_min=minimo,
            stock_act=inicial, id_categoria=mapa_cat[categoria],
        ))
    productos = repo_prod.listar()
    print(f"Productos creados: {len(productos)}")

    # --- Historial de ventas ---
    # Se recorre día por día. Cada cierto tiempo llega mercancía nueva
    # (entradas), tal como ocurriría en un negocio real; así las ventas no
    # se detienen por falta de existencia.
    ventas_creadas = 0
    entradas = 0

    for dias_atras in range(DIAS_DE_HISTORIAL, -1, -1):
        dia = date.today() - timedelta(days=dias_atras)

        # Reabastecimiento cada 5 días: se surten los productos bajos.
        if dias_atras % 5 == 0:
            for producto in repo_prod.listar():
                if producto.stock_act < producto.stock_min * 2:
                    repo_mov.registrar_entrada(
                        producto.id, random.choice([24, 36, 48]))
                    entradas += 1

        # Los fines de semana se vende más.
        es_fin_de_semana = dia.weekday() >= 5
        cantidad_ventas = random.randint(3, 7) if es_fin_de_semana \
            else random.randint(1, 5)

        for _ in range(cantidad_ventas):
            hora = f"{random.randint(9, 20):02d}:" \
                   f"{random.randint(0, 59):02d}:00"
            venta = Venta(
                id_usuario=random.choice(ids_usuarios),
                fecha=dia.isoformat(), hora=hora,
            )

            # Se toman productos con existencia suficiente en ese momento.
            disponibles = [p for p in repo_prod.listar() if p.stock_act > 5]
            if not disponibles:
                break
            # Los productos del inicio de la lista se venden más seguido.
            pesos = [max(1, len(disponibles) - i)
                     for i in range(len(disponibles))]
            elegidos = []
            for _ in range(random.randint(1, 4)):
                producto = random.choices(disponibles, weights=pesos, k=1)[0]
                if producto.id not in [d.id_producto for d in elegidos]:
                    elegidos.append(DetalleVenta(
                        id_producto=producto.id,
                        cantidad=random.randint(1, 3),
                        precio_unitario=producto.precio,
                        nombre_producto=producto.nombre,
                    ))
            for detalle in elegidos:
                venta.agregar_detalle(detalle)

            if venta.esta_vacia():
                continue
            try:
                repo_venta.registrar_venta(venta)
                ventas_creadas += 1
            except ValueError:
                # Si no alcanzó la existencia, simplemente se omite.
                continue

    print(f"Ventas registradas: {ventas_creadas}")
    print(f"Entradas de inventario registradas: {entradas}")

    # --- Ajuste de existencias mínimas ---
    # En los productos con menor existencia, el negocio decide exigir un
    # inventario mínimo mayor al que tiene ahora. Eso genera alertas de
    # reabastecimiento reales, sin alterar el historial de ventas.
    con_menor_stock = sorted(repo_prod.listar(),
                             key=lambda p: p.stock_act)[:4]
    for producto in con_menor_stock:
        producto.stock_min = producto.stock_act + random.randint(3, 8)
        repo_prod.actualizar(producto)

    bajos = repo_prod.listar_bajo_minimo()
    print(f"Productos por debajo del mínimo: {len(bajos)}")
    print("\nDatos de ejemplo cargados correctamente.")


if __name__ == "__main__":
    cargar()
