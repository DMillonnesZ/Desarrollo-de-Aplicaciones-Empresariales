from django.db import transaction
from django.db.models import F
from rest_framework import status, viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from catalogo.models import Producto
from .models import Cliente, DetallePedido, Pedido
from .serializers import CrearPedidoSerializer, PedidoSerializer


class StockInsuficienteError(Exception):
    pass


class PedidoViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = PedidoSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = Pedido.objects.select_related('cliente', 'pago').prefetch_related('detalles__producto')
        if self.request.user.is_staff:
            return qs
        return qs.filter(cliente__usuario=self.request.user)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def crear_pedido(request):
    entrada = CrearPedidoSerializer(data=request.data)
    entrada.is_valid(raise_exception=True)
    datos = entrada.validated_data
    try:
        cliente = Cliente.objects.get(usuario=request.user)
    except Cliente.DoesNotExist:
        return Response({'detail': 'La cuenta no tiene un cliente asociado.'}, status=403)

    cantidad = datos['cantidad']
    try:
        with transaction.atomic():
            producto = Producto.objects.select_for_update().get(pk=datos['producto'].pk)
            actualizados = Producto.objects.filter(
                pk=producto.pk, activo=True, stock__gte=cantidad,
            ).update(stock=F('stock') - cantidad)
            if not actualizados:
                raise StockInsuficienteError('Producto inactivo o stock insuficiente.')
            # Ignora cualquier total, precio o cliente enviado desde React.
            total = producto.precio * cantidad
            pedido = Pedido.objects.create(cliente=cliente, estado='PENDIENTE', total=total)
            DetallePedido.objects.create(pedido=pedido, producto=producto,
                cantidad=cantidad, precio_unitario=producto.precio)
    except (StockInsuficienteError, Producto.DoesNotExist):
        return Response({'detail': 'Producto no disponible o stock insuficiente.'}, status=400)
    return Response(PedidoSerializer(pedido).data, status=status.HTTP_201_CREATED)
