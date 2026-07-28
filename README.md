# Sistema de Control y Análisis de Inventario y Punto de Venta

Aplicación de escritorio en **Python + Tkinter + SQLite**, con Programación
Orientada a Objetos, roles de usuario, punto de venta y análisis estadístico
con Matplotlib.

## Cómo ejecutar

1. Tener **Python 3.x** instalado.
2. Instalar la única dependencia externa:

   ```
   pip install matplotlib
   ```

   (Tkinter y sqlite3 ya vienen con Python. En Linux, si falta Tkinter:
   `sudo apt install python3-tk`.)

3. Ejecutar desde la carpeta del proyecto:

   ```
   python main.py
   ```

4. Iniciar sesión con alguna de las dos cuentas iniciales:

   - **Administrador:** usuario `admin` / contraseña `admin123`
   - **Vendedor:** usuario `vendedor` / contraseña `vendedor123`

   Cada rol ve un menú distinto. La base de datos (`inventario.db`) se crea
   sola la primera vez.

## Roles

- **Administrador:** acceso completo (productos, categorías, usuarios,
  entradas de inventario, punto de venta y reportes).
- **Vendedor:** solo punto de venta y consulta de inventario.

## Estructura del proyecto

```
inventario_pos/
├── main.py                  # Punto de entrada
├── config.py                # Rutas y constantes
├── requirements.txt
├── basedatos/
│   ├── conexion.py          # Conexión única a SQLite (Singleton)
│   └── inicializar.py       # Crea tablas + admin por defecto
├── modelos/                 # Clases del dominio (POO)
│   ├── usuario.py
│   ├── categoria.py
│   ├── producto.py
│   ├── movimiento.py
│   └── venta.py             # Venta y DetalleVenta
├── repositorios/            # Acceso a datos (CRUD) separado de la lógica
│   ├── usuario_repo.py
│   ├── categoria_repo.py
│   ├── producto_repo.py
│   ├── movimiento_repo.py
│   └── venta_repo.py
├── estadistica/
│   └── analisis.py          # Promedios, desviación, predicción, gráficas
└── interfaz/
    ├── tema.py              # Paleta de colores, tipografía y estilos
    ├── componentes.py       # Botones, tarjetas y campos reutilizables
    ├── login.py             # Pantalla de inicio de sesión
    ├── aplicacion.py        # Ventana principal con menú lateral
    └── vistas/              # Una pantalla por módulo
        ├── inicio.py        # Panel con indicadores y alertas
        ├── punto_venta.py
        ├── productos.py
        ├── categorias.py
        ├── movimientos.py
        ├── usuarios.py
        └── reportes.py
```

## Diseño de la interfaz

La aplicación usa **una sola ventana** con un menú lateral fijo; el área de
contenido cambia según la opción elegida, en lugar de abrir ventanas sueltas.
El menú se arma según el rol: el vendedor solo ve las opciones permitidas.

Todos los colores y tipografías están centralizados en `interfaz/tema.py`,
así que el aspecto completo se puede modificar desde un solo archivo.

## Datos de ejemplo

El proyecto se entrega con `inventario.db` ya cargado: 5 categorías,
18 productos, más de 100 ventas repartidas en varias semanas, entradas de
inventario y 4 productos por debajo de su mínimo (para ver las alertas).

Si quieres empezar con la base vacía, borra `inventario.db` y ejecuta
`python main.py`. Para volver a generar los datos de ejemplo:

```
python datos_ejemplo.py
```

## Flujo de trabajo sugerido (para probarlo)

1. Entra como `admin`.
2. Crea una o dos **categorías**.
3. Crea **productos** (asigna categoría, precio y stock mínimo).
4. Registra **entradas de inventario** para tener existencia.
5. Ve al **punto de venta**, arma un carrito y cobra.
6. Abre **reportes** para ver promedios, gráficas y alertas de stock.

## Notas técnicas

- Las contraseñas se guardan con **hash SHA-256**, no en texto plano.
- Cada venta se registra en **una transacción**: si algo falla, se revierte
  todo para no descuadrar el inventario.
- Las claves foráneas están activadas (`PRAGMA foreign_keys = ON`) para
  mantener la integridad referencial.
