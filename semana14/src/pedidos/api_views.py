import uuid

from django.db import transaction
from django.db.models import F
from rest_framework import status, viewsets
from rest_framework.decorators import api_view
from rest_framework.response import Response

from catalogo.models import Producto

from .models import Cliente, DetallePedido, Pago, Pedido
from .serializers import CrearPedidoSerializer, PedidoSerializer


class StockInsuficienteError(Exception):
    """Se lanza dentro de transaction.atomic para forzar el rollback."""


class PedidoViewSet(viewsets.ReadOnlyModelViewSet):
    """Consulta de pedidos: GET /api/pedidos/ y GET /api/pedidos/<id>/.
    Los pedidos se crean con crear_pedido (reglas de negocio), no con un POST genérico."""
    queryset = (
        Pedido.objects.select_related('cliente', 'pago')
        .prefetch_related('detalles__producto')
    )
    serializer_class = PedidoSerializer


@api_view(['POST'])
def crear_pedido(request):
   
    entrada = CrearPedidoSerializer(data=request.data)
    entrada.is_valid(raise_exception=True)  # 400 si el JSON no es válido
    datos = entrada.validated_data

    try:
        cliente = Cliente.objects.get(pk=datos['cliente'])
    except Cliente.DoesNotExist:
        return Response({'cliente': 'El cliente no existe.'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        with transaction.atomic():
            pedido = Pedido.objects.create(cliente=cliente, estado='PENDIENTE')
            total = 0
            for item in datos['items']:
                try:
                    producto = Producto.objects.get(pk=item['producto'], activo=True)
                except Producto.DoesNotExist:
                    raise StockInsuficienteError(
                        f"El producto {item['producto']} no existe o no está activo."
                    )
                cantidad = item['cantidad']

                # Descuento atómico: la condición stock >= cantidad y el descuento son un solo UPDATE.
                actualizados = Producto.objects.filter(
                    pk=producto.pk, stock__gte=cantidad
                ).update(stock=F('stock') - cantidad)
                if actualizados == 0:
                    raise StockInsuficienteError(
                        f'Stock insuficiente de {producto.nombre} '
                        f'(disponible: {producto.stock}, solicitado: {cantidad}).'
                    )

                DetallePedido.objects.create(
                    pedido=pedido, producto=producto, cantidad=cantidad,
                    precio_unitario=producto.precio,  # precio tomado de la BD
                )
                total += cantidad * producto.precio

            pedido.total = total  # total calculado en el servidor
            pedido.save(update_fields=['total'])

            # Pago simulado (en la Semana 16 se reemplaza por la pasarela real).
            Pago.objects.create(
                pedido=pedido, monto=total, metodo='SIMULADO',
                estado='APROBADO', referencia=f'SIM-{uuid.uuid4().hex[:10].upper()}',
            )
            pedido.estado = 'PAGADO'
            pedido.save(update_fields=['estado'])
    except StockInsuficienteError as exc:
        # El rollback ya ocurrió al salir del atomic: no hay pedido ni cambios de stock.
        return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)

    pedido = Pedido.objects.select_related('cliente', 'pago').prefetch_related(
        'detalles__producto').get(pk=pedido.pk)
    return Response(PedidoSerializer(pedido).data, status=status.HTTP_201_CREATED)
