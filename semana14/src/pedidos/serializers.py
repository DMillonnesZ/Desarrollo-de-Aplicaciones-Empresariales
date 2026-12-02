from rest_framework import serializers

from .models import DetallePedido, Pago, Pedido


class DetallePedidoSerializer(serializers.ModelSerializer):
    producto = serializers.CharField(source='producto.nombre', read_only=True)

    class Meta:
        model = DetallePedido
        fields = ['producto', 'cantidad', 'precio_unitario']


class PagoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pago
        fields = ['referencia', 'monto', 'metodo', 'estado']


class PedidoSerializer(serializers.ModelSerializer):
    cliente = serializers.CharField(source='cliente.nombre', read_only=True)
    detalles = DetallePedidoSerializer(many=True, read_only=True)
    pago = PagoSerializer(read_only=True)

    class Meta:
        model = Pedido
        fields = ['id', 'cliente', 'fecha', 'estado', 'total', 'detalles', 'pago']


# Entrada de crear_pedido: solo producto y cantidad. El precio NO se acepta del navegador.
class ItemPedidoSerializer(serializers.Serializer):
    producto = serializers.IntegerField(min_value=1)
    cantidad = serializers.IntegerField(min_value=1)


class CrearPedidoSerializer(serializers.Serializer):
    cliente = serializers.IntegerField(min_value=1)
    items = ItemPedidoSerializer(many=True, allow_empty=False)
