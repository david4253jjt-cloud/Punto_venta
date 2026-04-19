# Sistema de Inventario y Ventas

Una aplicación completa para la gestión de inventario y ventas con interfaz gráfica.

## Características

-  Gestión completa de inventario
-  Sistema de ventas
-  Historial de transacciones
-  Generación de tickets PDF
-  Sistema de autenticación de usuarios
-  Interfaz moderna con CustomTkinter

## Requisitos del Sistema

- Windows 10/11
- MySQL Server 8.0+
- Conexión a base de datos MySQL

## Instalación y Configuración

### 1. Base de Datos

Asegúrate de tener MySQL Server instalado y ejecutándose. Crea una base de datos llamada `inventario_db`.

### 2. Configuración

Edita el archivo `.env` con tus credenciales de MySQL:

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=tu_usuario_mysql
DB_PASSWORD=tu_password_mysql
DB_NAME=inventario_db
```

### 3. Usuario Administrador

El sistema incluye un usuario administrador por defecto:
- **Usuario:** admin
- **Contraseña:** admin123

## Uso

### Ejecutable (Recomendado)

1. Ejecuta `InventarioVentas.exe` desde la carpeta `dist/InventarioVentas/`
2. Inicia sesión con las credenciales de administrador


### Desde Código Fuente

```bash
# Instalar dependencias
pip install -r requirements.txt

# Ejecutar aplicación
python main.py
```

## Estructura del Proyecto

```
inventario_ventas/
├── main.py                 # Punto de entrada principal
├── config.py              # Configuración de la aplicación
├── requirements.txt       # Dependencias Python
├── .env                   # Variables de entorno (configurar)
├── firebase_credentials.json  # Credenciales de Firebase
├──
├── models/                # Modelos de datos
│   ├── database.py        # Conexión a base de datos
│   ├── user_model.py      # Modelo de usuarios
│   ├── producto_model.py  # Modelo de productos
│   └── ...
├──
├── views/                 # Interfaces de usuario
│   ├── login_view.py      # Ventana de login
│   ├── main_window.py     # Ventana principal
│   ├── productos_view.py  # Gestión de productos
│   └── ...
├──
├── controllers/           # Lógica de negocio
├── utils/                 # Utilidades
│   └── generador_tickets.py  # Generación de tickets PDF
├──
└── assets/                # Recursos gráficos
    └── icons/
```

## Funcionalidades

### Gestión de Inventario
- Agregar, editar y eliminar productos
- Control de stock y stock mínimo
- Categorización de productos
- Búsqueda y filtrado

### Sistema de Ventas
- Crear nuevas ventas
- Agregar productos al carrito
- Cálculo automático de totales
- Generación de tickets PDF

### Historial
- Ver todas las ventas realizadas
- Filtrar por fecha
- Detalles completos de cada venta

### Sistema de Usuarios
- Autenticación segura con bcrypt
- Roles de usuario (admin/usuario)
- Información del usuario en la interfaz

## Desarrollo

### Generar Ejecutable

```bash
# Instalar PyInstaller
pip install pyinstaller

# Generar ejecutable
pyinstaller --clean InventarioVentas.spec
```

El ejecutable se generará en la carpeta `dist/`.

## Tecnologías Utilizadas

- **Python 3.8+**
- **CustomTkinter** - Interfaz gráfica moderna
- **MySQL** - Base de datos
- **PyMySQL** - Conector MySQL para Python
- **bcrypt** - Hashing de contraseñas
- **FPDF2** - Generación de PDFs
- **python-dotenv** - Gestión de variables de entorno
- **PyInstaller** - Empaquetado de aplicaciones

## Licencia

Este proyecto es de uso educativo y personal.

## Soporte

Para soporte técnico o reportar problemas, por favor contacta al desarrollador.