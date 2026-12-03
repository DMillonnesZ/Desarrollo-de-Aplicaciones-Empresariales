from django.db.models import ProtectedError
from rest_framework import filters, status, viewsets
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAdminUser

from .models import Categoria, Producto
from .serializers import CategoriaSerializer, ProductoSerializer


class EliminarProtegidoMixin:
    """Si el registro tiene datos relacionados (PROTECT) responde 409 en vez de 500."""

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {'detail': 'No se puede eliminar: tiene registros relacionados.'},
                status=status.HTTP_409_CONFLICT,
            )


class PermisosCatalogoMixin:
    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            return [AllowAny()]
        return [IsAdminUser()]


class CategoriaViewSet(PermisosCatalogoMixin, EliminarProtegidoMixin, viewsets.ModelViewSet):
    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer


class ProductoViewSet(PermisosCatalogoMixin, EliminarProtegidoMixin, viewsets.ModelViewSet):
    """Controlador del catálogo: list, create, retrieve, update, partial_update y destroy."""
    queryset = Producto.objects.select_related('categoria')
    serializer_class = ProductoSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['nombre', 'categoria__nombre']
