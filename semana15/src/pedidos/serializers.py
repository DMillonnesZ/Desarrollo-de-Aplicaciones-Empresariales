from rest_framework import serializers

from catalogo.models import Producto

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
        read_only_fields = fields


# Ejercicio 6: únicamente producto y cantidad; cliente y total son del servidor.
class CrearPedidoSerializer(serializers.Serializer):
    producto = serializers.PrimaryKeyRelatedField(queryset=Producto.objects.all())
    cantidad = serializers.IntegerField(min_value=1, max_value=20)

    def validate_producto(self, producto):
        if not producto.activo:
            raise serializers.ValidationError('El producto no está activo.')
        return producto

    def validate(self, attrs):
        if attrs['producto'].stock < attrs['cantidad']:
            raise serializers.ValidationError({'cantidad': 'Stock insuficiente.'})
        return attrs
