from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token

from catalogo.api_views import CategoriaViewSet, ProductoViewSet
from pedidos.api_views import PedidoViewSet, crear_pedido
from vetcar.api_urls import router as vetcar_router

# Semana 14, Ejercicio 6: UN solo router publica todas las rutas de la API bajo /api/.
router = DefaultRouter()
router.register('productos', ProductoViewSet, basename='producto')
router.register('categorias', CategoriaViewSet, basename='categoria')
router.register('pedidos', PedidoViewSet, basename='pedido')
# Rutas de VetCar (Semanas 8 y 12 y Parte 2 de la Semana 14): medicamentos, consultas, etc.
for prefijo, viewset, basename in vetcar_router.registry:
    router.register(prefijo, viewset, basename=basename)

urlpatterns = [
    path('api/login/', obtain_auth_token, name='api_login'),
    path('admin/', admin.site.urls),
    # Rutas HTML de prácticas anteriores: desactivadas en Parte 1 para no exponer datos.
    # path('taller/', include('taller.urls')),
    # path('vetcar/', include('vetcar.urls')),
    # Debe ir ANTES del router para que 'pedidos/crear/' no se confunda con 'pedidos/<id>/'.
    path('api/pedidos/crear/', crear_pedido, name='crear_pedido'),
    path('api/', include(router.urls)),
]
