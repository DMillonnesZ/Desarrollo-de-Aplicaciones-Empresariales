# Laboratorio 15 — Café Andino (ejercicios 1–8)

Adaptación de Semana 14. Se conserva el código de VetCar para la Parte 2; las rutas HTML antiguas están desactivadas y sus API requieren staff durante esta parte. No se incluye la base de datos original, entornos virtuales ni node_modules. La base de datos nueva se crea con migrate. Django 5.2 LTS según el requisito de la guía. El frontend conserva las dependencias y lock de la semana 14.

## Arranque (PowerShell, desde la carpeta semana15)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
cd src
$env:DJANGO_DEBUG="True"
$env:DJANGO_SECRET_KEY=(python -c "import secrets; print(secrets.token_urlsafe(64))")
$env:DJANGO_ALLOWED_HOSTS="localhost,127.0.0.1"
python manage.py makemigrations
python manage.py migrate
python manage.py shell -c "exec(open('seed_lab15.py', encoding='utf-8').read())"
python manage.py check
python manage.py runserver 127.0.0.1:8000
```
El seed se ejecuta una sola vez y pide una contraseña de prueba de al menos 10 caracteres. Usuarios: lucia, mario, adminlab. Guarde la contraseña solo para la práctica. Si PowerShell bloquea la activación, use `Set-ExecutionPolicy -Scope Process Bypass` o invoque `.venv\Scripts\python.exe` directamente desde la raíz. Las variables de entorno deben configurarse en cada nueva terminal del backend.

Segunda terminal, desde semana15:
```powershell
cd frontend
npm ci
npm run dev -- --host 127.0.0.1 --port 5173 --strictPort
```
Abrir http://127.0.0.1:5173 . API: http://127.0.0.1:8000/api/ . Use Node LTS compatible con el package-lock.

## Ejercicio 2
Desde src con el entorno activo y las variables definidas:
```python
python manage.py shell
from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password, check_password
from getpass import getpass
clave = getpass('Clave de demostracion: ')
u = User.objects.create_user(username='hashdemo', password=clave)
print(u.password)
h = make_password(clave)
print(h)
print(check_password(clave, h))
print(check_password('incorrecta', h))
exit()
```
Resultados previstos: hash con formato PBKDF2, True, False. Ocultar parte de los hashes al capturar. Ejecutar creación una sola vez.

## Ejercicios 3–6
El seed contiene create_user, relación OneToOne y dos pedidos por usuario, además de authenticate. Revise su salida real y los IDs. En Postman o Thunder Client use JSON y seleccione No Auth si quiere hacer una solicitud sin token; para el resto agregue manualmente `Authorization: Token [token]` en Headers. No use Bearer.

| Prueba | Perfil | Método y ruta | Esperado |
|---|---|---|---|
| Login válido | Cliente | POST /api/login/ | 200 |
| Login inválido | Cliente | POST /api/login/ | 400 |
| Listar productos | Anónimo | GET /api/productos/ | 200 |
| Detalle producto existente | Anónimo | GET /api/productos/ID/ | 200 |
| Crear producto | Anónimo | POST /api/productos/ | 401 |
| Crear producto | Cliente | POST /api/productos/ | 403 |
| Editar / borrar producto | Cliente | PATCH / DELETE /api/productos/ID/ | 403 |
| Crear producto válido | Staff | POST /api/productos/ | 201 |
| Editar producto | Staff | PATCH /api/productos/ID/ | 200 |
| Borrar producto nuevo sin relaciones | Staff | DELETE /api/productos/ID/ | 204 |
| Pedidos | Anónimo | GET /api/pedidos/ | 401 |
| Pedidos propios | Cliente | GET /api/pedidos/ | 200 |
| Pedido ajeno | Cliente | GET /api/pedidos/ID_AJENO/ | 404 |
| Todos los pedidos | Staff | GET /api/pedidos/ | 200 |
| Cantidad 0 o >20 | Cliente | POST /api/pedidos/crear/ | 400 |
| Producto inexistente/inactivo o sin stock | Cliente | POST /api/pedidos/crear/ | 400 |
| Total manipulado | Cliente | POST /api/pedidos/crear/ | 201, total real |

Login JSON: `{"username":"lucia","password":"TU_CLAVE_DE_PRUEBA"}`. Para el POST de producto usa `{"nombre":"Producto de prueba","precio":"10.00","stock":10,"activo":true,"categoria":1}` (verifica ID con GET /api/categorias/). PATCH `{"stock":12}`. Para pedidos usa `{"producto":1,"cantidad":2,"total":"0.01"}` (verifica ID y precio con GET /api/productos/). Usa el ID real del pedido de Mario que imprime el seed al probar IDOR con el token de Lucía. No se acepta cliente del navegador: lo determina request.user. Un pedido válido queda PENDIENTE, no genera pago simulado. DELETE exitoso devuelve 204 (sin cuerpo).

Tabla de tokens: en shell `from rest_framework.authtoken.models import Token; print(Token._meta.db_table); print(list(Token.objects.values_list('user__username','created')))`; no mostrar la clave del token. 

## Ejercicio 7
Abrir frontend, ingresar como lucia, ver sus pedidos, cerrar sesión y entrar como mario. F12 > Network > Fetch/XHR > pedidos/ > Headers > Request Headers. Ocultar el valor del token. Para demostrar 401, modificar temporalmente cafe_token a un valor inválido desde Application > Session Storage y recargar. El interceptor vuelve al login. SessionStorage reduce persistencia pero sigue expuesto a XSS; cerrar sesión local no revoca el token del servidor.

## Ejercicio 8
Detener runserver con Ctrl+C y desde src:
```powershell
$env:DJANGO_DEBUG="False"
python manage.py check --deploy
$env:DJANGO_DEBUG="True"
python manage.py check
python manage.py test
```
HSTS inicial 3600, cookies seguras y redirección SSL solo sin DEBUG. Puede aparecer W021 por no solicitar HSTS preload (deliberado; exige HTTPS en el dominio y subdominios). Capturar la salida real; no afirmar que se ejecutó si no se ejecutó. El entorno local usa HTTP, no dejar DEBUG=False para runserver. Para frontend: npm run lint y npm run build.

## Git
Desde raíz, si es repositorio nuevo: `git init`. `git check-ignore -v .env src/.env src/db.sqlite3 frontend/node_modules frontend/dist`. Verificar `git status --short` y `git ls-files` antes de publicar. No guardar contraseñas, tokens, claves reales ni archivos .env. Las pruebas de este README son resultados esperados; registrar los obtenidos después de ejecutarlas.

## Capturas para el Word
1. Tabla y explicación teórica (no exige captura de ejecución).
2. Shell con create_user, hash, True y False (ocultar hashes parcialmente).
3. models.py, migraciones y seed_lab15.py con salida de cuatro pedidos y authenticate.
4. settings.py, urls.py, POST login 200, GET pedidos 200 y sin token 401, tabla authtoken_token sin claves.
5. catalogo/api_views.py y pedidos/api_views.py, solicitudes de los tres perfiles y 404 del pedido ajeno.
6. pedidos/serializers.py y creación en api_views.py; tres POST con cantidad 0, inexistente, total manipulado.
7. Login.jsx, api.js, MisPedidos.jsx, login, listado, Network y retorno a login por 401.
8. settings.py, check --deploy, .gitignore y git check-ignore. No mostrar valores secretos.
