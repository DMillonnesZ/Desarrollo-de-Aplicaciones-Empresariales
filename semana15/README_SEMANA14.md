## Frontend (React + Vite)

Interfaz de React del proyecto VetCar.

cd frontend
npm install
npm run dev   # http://localhost:5173/

Muestra: medicamentos y consultas con sus recetas (Parte 1) y veterinarios y mascotas con sus seguimientos clínicos (Parte 2).

### Semana 11 — Comunicación entre componentes

- `src/practica/`: mini catálogo con carrito (props, funciones por props, estado elevado, estado derivado, buscador compartido y `useEffect`).
- Panel de veterinarios (`src/components/PanelVeterinarios.jsx`): el padre guarda el estado y reparte los datos por props a `BuscadorVeterinarios`, `VeterinarioListado` (con `VeterinarioFila`), `VeterinarioForm` y `ResumenVeterinarios`. Los hijos avisan con `onEliminar`, `onCambiarEstado`, `onGuardar`, `onBuscar` y `onEstado`. Incluye un `useEffect` para el título de la pestaña y un aviso temporal con limpieza.

### Semana 12 — React consume la API de Django (Ajax)

El panel de veterinarios y la práctica de medicamentos ya no usan datos escritos a mano: piden los datos a la API REST de la Semana 8 con Axios.

**Cómo ejecutar Django y React a la vez (dos terminales)**

```
# Terminal 1 - Django (puerto 8000)
pip install -r requirements.txt
cd src
python manage.py migrate
python manage.py runserver

# Terminal 2 - React (puerto 5173)
cd frontend
npm install
npm install axios
npm run dev
```

Abrir http://localhost:5173/

**Configuración de CORS (`src/config/settings.py`)**

- `corsheaders` en `INSTALLED_APPS`.
- `corsheaders.middleware.CorsMiddleware` en la parte alta de `MIDDLEWARE`.
- `CORS_ALLOWED_ORIGINS = ['http://localhost:5173', 'http://127.0.0.1:5173']`.

**Endpoints que usa el panel (base `http://127.0.0.1:8000/api`)**

| Operación | Método | URL | Código |
|---|---|---|---|
| Listar / buscar / filtrar | GET | `/veterinarios/?search=ana&activo=true` | 200 |
| Crear | POST | `/veterinarios/` | 201 (400 si no valida) |
| Editar | PATCH | `/veterinarios/<id>/` | 200 |
| Eliminar | DELETE | `/veterinarios/<id>/` | 204 (404 si no existe, 409 si tiene atenciones) |
| Especialidades del formulario | GET | `/especialidades/` | 200 |
| Práctica: medicamentos | GET, POST, PATCH, DELETE | `/medicamentos/` | 200, 201, 200, 204 |

La API todavía no tiene autenticación ni permisos: cualquier persona puede listar, crear, modificar y eliminar registros.

### Semana 13 — Diseño de una tienda en línea (práctica: cafetería)

Esta semana no se escriben modelos ni API: se **diseña** la tienda y se crea solo la estructura. Los modelos y la API se programan en la Semana 14.

**Tipo de comercio y canales:** B2C (la cafetería vende al consumidor final). Los canales web, móvil (m-commerce) y redes sociales (social commerce) consumirían la misma API de Django.

**Módulos y semana en que se implementan**

| Módulo | Semana |
|---|---|
| Catálogo (categorías y productos) | S14 |
| Pedidos (carrito → pedido y detalle) | S14 |
| Usuarios y roles | S15 |
| Seguridad (autenticación y permisos) | S15 |
| Inventario (stock) | S15 |
| Pagos (pasarela externa) | S16 |
| Notificaciones | S16 |
| Panel administrativo | S16 |

**Roles:** visitante (explora el catálogo), cliente (carrito, pedidos, pagos) y administrador (gestiona productos, stock y pedidos).

**Requisitos (resumen)**

- Funcionales: listar productos con precio y stock; agregar al carrito; confirmar un pedido con su detalle; consultar el estado del pedido; gestionar productos (administrador).
- No funcionales: la lista de productos responde en menos de 2 s con 100 productos; todo acceso a datos de clientes exige autenticación; el sistema nunca almacena el número de tarjeta; la interfaz es usable en pantalla de 360 px de ancho; los importes se guardan con precisión de 2 decimales.

**Reglas de negocio**

| Regla | Dónde se aplica | Error que evita |
|---|---|---|
| El precio se lee de la base de datos, no del navegador | Django | Que alguien cambie el precio desde el navegador |
| El stock se valida en el servidor | Django (React solo avisa) | Vender más unidades de las que hay |
| El dinero usa `DecimalField`/`Decimal`, nunca `float` | Django | Errores de redondeo en totales |
| Los datos de tarjeta los procesa la pasarela; el sistema solo recibe un token | Pasarela + Django | Almacenar datos sensibles de pago |
| Carrito ≠ pedido: el carrito es temporal en React; el pedido se guarda en Django con su detalle | React y Django | Pedidos incompletos o sin detalle |

**Arquitectura y flujo**

```
Usuario → Pantalla de React (pages y components) → Axios (api.js)
→ Django: URL → Router → ViewSet de la app → Serializer (valida y convierte a JSON)
→ Django ORM → SQLite → Response (JSON y código de estado) → React vuelve a dibujar la pantalla
```

**Estructura creada**

```
src/
├── catalogo/   # app nueva (Semana 13): categorías y productos (modelos en S14)
├── pedidos/    # app nueva (Semana 13): pedidos y detalle (modelos en S14)
└── config/settings.py   # 'catalogo' y 'pedidos' registradas en INSTALLED_APPS

frontend/src/
├── api.js                          # instancia única de Axios (baseURL http://127.0.0.1:8000/api)
├── components/ProductoCard.jsx     # vacío: tarjeta de producto (S14)
└── pages/ProductosPage.jsx         # vacío: pantalla /productos (S14)
```

**Mapa de rutas**

| Recurso | Ruta de la API de Django | Ruta de React |
|---|---|---|
| Productos | `/api/productos/` | `/productos` |
| Detalle de producto | `/api/productos/<id>/` | `/productos/<id>` |
| Categorías | `/api/categorias/` | `/categorias` |
| Pedidos | `/api/pedidos/` | `/pedidos` |
| Detalle de pedido | `/api/pedidos/<id>/` | `/pedidos/<id>` |

La ruta de la API devuelve JSON y la atiende Django; la ruta de React decide qué pantalla se dibuja en el navegador.

**Verificación**

```
cd src
python manage.py check          # System check identified no issues (0 silenced).
python manage.py runserver

cd frontend
npm run build
```

`node_modules` y `dist` están ignorados por `frontend/.gitignore` y no se suben al repositorio.

### Semana 14 — Componentes de una aplicación de comercio electrónico

**Cómo ejecutar el proyecto (dos terminales)**

```
# Terminal 1 - Django (puerto 8000)
python -m venv venv
venv\Scripts\activate          # Windows (en Linux/Mac: source venv/bin/activate)
pip install -r requirements.txt
cd src
python manage.py migrate
python manage.py shell < seed_tienda.py      # datos de la cafetería
python manage.py shell < seed_datos.py       # datos de VetCar
python manage.py shell < seed_parte2.py
python manage.py check
python manage.py runserver

# Terminal 2 - React (puerto 5173)
cd frontend
npm install
npm run lint
npm run build
npm run dev
```

Abrir http://localhost:5173/ (React) y http://127.0.0.1:8000/api/ (API navegable).

**Componentes y dónde están**

| Componente | Cafetería (Parte 1) | VetCar (Parte 2) |
|---|---|---|
| Base de datos (modelos y migraciones) | `catalogo/models.py` (Categoria, Producto) y `pedidos/models.py` (Cliente, Pedido, DetallePedido, Pago) | `vetcar/models.py` (Medicamento, Consulta, DetalleReceta, Mascota, Veterinario...) |
| Serializer (valida y convierte a JSON) | `catalogo/serializers.py` (`validate_precio`) y `pedidos/serializers.py` | `vetcar/serializers.py` (`validate_precio_unitario`, `RegistrarRecetaSerializer`) |
| Controlador (ViewSet / view) | `catalogo/api_views.py` (ProductoViewSet) y `pedidos/api_views.py` (`crear_pedido`) | `vetcar/api_views.py` (MedicamentoViewSet, acción `registrar-receta`) |
| Rutas | `config/urls.py` (DefaultRouter) | las mismas, bajo `/api/` |
| Vistas de React | `frontend/src/pages/ProductosPage.jsx`, `components/ProductoCard.jsx` | `pages/MedicamentosPage.jsx` (listado) y `pages/MedicamentoDetallePage.jsx` (detalle) |

**Rutas de la API (base `http://127.0.0.1:8000/api`)**

| Método | Ruta | Acción | Código |
|---|---|---|---|
| GET | `/productos/` (`?search=`) | Listar / buscar | 200 |
| POST | `/productos/` | Crear (400 si precio <= 0) | 201 |
| GET | `/productos/<id>/` | Detalle | 200 |
| PUT / PATCH | `/productos/<id>/` | Editar | 200 |
| DELETE | `/productos/<id>/` | Eliminar | 204 (409 si la categoría/producto está en uso) |
| GET | `/categorias/` | Listar categorías | 200 |
| POST | `/pedidos/crear/` | Crear pedido + pago simulado | 201 (400 si no hay stock) |
| GET | `/pedidos/` y `/pedidos/<id>/` | Consultar pedidos | 200 |
| GET, POST, PATCH, DELETE | `/medicamentos/` y `/medicamentos/<id>/` | CRUD de la entidad principal de VetCar | 200, 201, 200, 204 |
| POST | `/consultas/<id>/registrar-receta/` | Receta con descuento de stock | 201 (400 si no hay stock) |

**Reglas de negocio aplicadas en el servidor (Django)**

- El precio se lee de la base de datos; el JSON del navegador no puede cambiarlo.
- El stock se descuenta con `F()` en un `UPDATE ... WHERE stock >= cantidad` dentro de `transaction.atomic`: si falla, no se guarda nada.
- El total (o el costo de la consulta) se calcula en Django con `Decimal`.
- `on_delete`: `PROTECT` en Producto→Categoria, DetallePedido→Producto, Pedido→Cliente y Pago→Pedido (no se pierde historial); `CASCADE` en DetallePedido→Pedido (el detalle no existe sin su pedido).

#### Módulo de pago (se implementa en la Semana 16)

**¿Cuándo se invoca?** Cuando el cliente confirma el pedido en React: el pedido se crea en estado `PENDIENTE` (con su detalle, el stock descontado y el total calculado en Django) y recién entonces Django llama a la pasarela de pago.

**Flujo:** Cliente (React) → Django crea el pedido `PENDIENTE` → Django solicita el cobro a la pasarela (Culqi, Niubiz, Mercado Pago o similar) → el cliente paga en la página/formulario seguro de la pasarela → la pasarela confirma a Django (respuesta o webhook) → Django registra el `Pago` y cambia el pedido a `PAGADO`.

**Datos que se envían a la pasarela:** monto total (calculado en el servidor), moneda (PEN), identificador del pedido, descripción corta y el correo del cliente. Los datos de la tarjeta los escribe el cliente directamente en la pasarela, que devuelve un *token*.

**Estados del pedido:** `PENDIENTE` (creado, sin pago confirmado) → `PAGADO` (pago aprobado) → `ENTREGADO` (producto entregado); desde `PENDIENTE` o `PAGADO` puede pasar a `CANCELADO` (con devolución del stock).

**Datos que SÍ se guardan:** monto, moneda, método, estado del pago, referencia/ID de transacción de la pasarela y fecha.

**Datos que NUNCA se guardan:** número completo de la tarjeta, CVV/CVC, fecha de vencimiento ni la clave del titular. Solo se guarda el token o la referencia que entrega la pasarela.

**En VetCar:** la misma lógica se aplica al cobro de una consulta: la `Consulta` (estados `PENDIENTE`, `ATENDIDA`, `CANCELADA`) acumula el costo de la atención y de las recetas (`costo`), y ese monto calculado en el servidor es el que se enviaría a la pasarela. En esta semana el pago es simulado (modelo `Pago` de la cafetería, estado del pedido `PAGADO`); la integración real se hará en la Semana 16.

**Verificación**

```
cd src
python manage.py check          # System check identified no issues (0 silenced).
python manage.py test           # 9 pruebas (catálogo, pedidos y receta de VetCar)

cd frontend
npm run lint
npm run build
```

`node_modules`, `dist`, `db.sqlite3` y `__pycache__` están ignorados por `.gitignore` y no se suben al repositorio.
