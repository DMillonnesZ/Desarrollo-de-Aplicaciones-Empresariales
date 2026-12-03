from django.db import IntegrityError, transaction
from django.db.models import F, ProtectedError
from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser

from .models import (
    Medicamento, Consulta, DetalleReceta, Raza, Veterinario, Mascota,
    Especialidad,
)
from .serializers import (
    MedicamentoSerializer, ConsultaSerializer,
    RazaSerializer, VeterinarioSerializer, MascotaSerializer,
    EspecialidadSerializer, RegistrarRecetaSerializer,
)


class StockInsuficienteError(Exception):
    """Se lanza dentro de transaction.atomic para forzar el rollback."""


class EliminarProtegidoMixin:
    """Semana 12: si el registro tiene datos relacionados (on_delete=PROTECT),
    responde 409 con un mensaje en vez de un error 500."""

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {'detail': 'No se puede eliminar: el registro tiene datos '
                           'relacionados (consultas, atenciones o recetas).'},
                status=status.HTTP_409_CONFLICT,
            )


class MedicamentoViewSet(EliminarProtegidoMixin, viewsets.ModelViewSet):
    permission_classes = [IsAdminUser]
    queryset = Medicamento.objects.all()
    serializer_class = MedicamentoSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['nombre', 'descripcion']
    ordering_fields = ['nombre', 'stock', 'precio_unitario']


class ConsultaViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAdminUser]
    serializer_class = ConsultaSerializer

    def get_queryset(self):
        qs = (
            Consulta.objects
            .select_related('mascota', 'veterinario')
            .prefetch_related('detalles_receta__medicamento')
        )
        estado = self.request.query_params.get('estado')
        if estado:
            qs = qs.filter(estado=estado.upper())
        return qs

    @action(detail=False, methods=['get'])
    def pendientes(self, request):
        qs = self.get_queryset().pendientes()
        serializer = self.get_serializer(qs, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'], url_path='registrar-receta')
    def registrar_receta(self, request, pk=None):
        """Semana 14, Ejercicio 11: operación principal de VetCar (equivale a "pedido con detalle").

        Reglas de negocio en el servidor:
          1. El precio se toma de Medicamento.precio_unitario (BD), no del JSON.
          2. El stock se descuenta con F() en un UPDATE condicionado.
          3. Todo dentro de transaction.atomic (si falla, no se guarda nada).
          4. El costo de la consulta se recalcula en Django (costo + cantidad * precio).
        """
        consulta = self.get_object()
        entrada = RegistrarRecetaSerializer(data=request.data)
        entrada.is_valid(raise_exception=True)  # 400 si el JSON no es válido
        datos = entrada.validated_data

        if consulta.estado == 'CANCELADA':
            return Response(
                {'detail': 'No se puede recetar en una consulta cancelada.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            medicamento = Medicamento.objects.get(pk=datos['medicamento'])
        except Medicamento.DoesNotExist:
            return Response({'medicamento': 'El medicamento no existe.'},
                            status=status.HTTP_400_BAD_REQUEST)
        cantidad = datos['cantidad']

        try:
            with transaction.atomic():
                DetalleReceta.objects.create(
                    consulta=consulta, medicamento=medicamento, cantidad=cantidad,
                    precio_unitario=medicamento.precio_unitario,  # precio de la BD
                    dosis=datos['dosis'], indicaciones=datos['indicaciones'],
                )
                actualizados = Medicamento.objects.filter(
                    pk=medicamento.pk, stock__gte=cantidad
                ).update(stock=F('stock') - cantidad)
                if actualizados == 0:
                    raise StockInsuficienteError(
                        f'Stock insuficiente de {medicamento.nombre} '
                        f'(disponible: {medicamento.stock}, solicitado: {cantidad}).'
                    )
                Consulta.objects.filter(pk=consulta.pk).update(
                    costo=F('costo') + cantidad * medicamento.precio_unitario
                )
        except StockInsuficienteError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        except IntegrityError:
            return Response(
                {'detail': 'Ese medicamento ya está en la receta de esta consulta.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        consulta = self.get_queryset().get(pk=consulta.pk)
        return Response(ConsultaSerializer(consulta).data, status=status.HTTP_201_CREATED)


class RazaViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAdminUser]
    queryset = Raza.objects.select_related('especie')
    serializer_class = RazaSerializer


class VeterinarioViewSet(EliminarProtegidoMixin, viewsets.ModelViewSet):
    permission_classes = [IsAdminUser]
    serializer_class = VeterinarioSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['nombre', 'colegiatura']
    ordering_fields = ['nombre', 'fecha_ingreso', 'cupos_disponibles']

    def get_queryset(self):
        qs = Veterinario.objects.prefetch_related('especialidades')
        activo = self.request.query_params.get('activo')
        if activo is not None:
            qs = qs.filter(activo=activo.lower() in ('true', '1', 'si'))
        return qs

    @action(detail=False, methods=['get'], url_path='con-cupos')
    def con_cupos(self, request):
        qs = self.get_queryset().activos().con_cupos()
        serializer = self.get_serializer(qs, many=True)
        return Response(serializer.data)


class MascotaViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAdminUser]
    serializer_class = MascotaSerializer

    def get_queryset(self):
        return (
            Mascota.objects
            .select_related('dueno', 'raza__especie', 'ficha_clinica')
            .prefetch_related('seguimientos__veterinario')
        )


class EspecialidadViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAdminUser]
    """Semana 12: lista de solo lectura para llenar el <select> del panel."""
    queryset = Especialidad.objects.all()
    serializer_class = EspecialidadSerializer
