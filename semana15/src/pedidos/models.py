from django.db import models
from django.conf import settings

from catalogo.models import Producto


class Cliente(models.Model):
    """Semana 14, Ejercicio 4: cliente de la cafetería."""
    nombre = models.CharField(max_length=100)
    correo = models.EmailField(unique=True)
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT,
        related_name="cliente_cafe", null=True, blank=True,
    )  # Nullable para conservar clientes antiguos sin cuenta.

    class Meta:
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class Pedido(models.Model):
    ESTADOS = [
        ('PENDIENTE', 'Pendiente'),
        ('PAGADO', 'Pagado'),
        ('ENTREGADO', 'Entregado'),
        ('CANCELADO', 'Cancelado'),
    ]

    # PROTECT: no se puede borrar un cliente que tiene pedidos (historial de ventas).
    cliente = models.ForeignKey(Cliente, on_delete=models.PROTECT, related_name='pedidos')
    fecha = models.DateTimeField(auto_now_add=True)
    estado = models.CharField(max_length=10, choices=ESTADOS, default='PENDIENTE')
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    class Meta:
        ordering = ['-fecha']

    def __str__(self):
        return f'Pedido #{self.pk} - {self.cliente.nombre} ({self.estado})'


class DetallePedido(models.Model):
    # CASCADE: el detalle no tiene sentido sin su pedido; si se borra el pedido se borra el detalle.
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name='detalles')
    # PROTECT: no se puede borrar un producto que ya fue vendido.
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT, related_name='detalles')
    cantidad = models.PositiveIntegerField()
    # Precio de ese momento, copiado de la base de datos (no viene del navegador).
    precio_unitario = models.DecimalField(max_digits=8, decimal_places=2)

    def __str__(self):
        return f'{self.producto.nombre} x{self.cantidad}'

    @property
    def subtotal(self):
        return self.cantidad * self.precio_unitario


class Pago(models.Model):
    """Pago simulado. En la Semana 16 lo reemplaza la pasarela real.

    NUNCA se guarda el número de tarjeta ni el CVV: solo el monto, el método y una referencia.
    """
    ESTADOS = [('APROBADO', 'Aprobado'), ('RECHAZADO', 'Rechazado')]

    pedido = models.OneToOneField(Pedido, on_delete=models.PROTECT, related_name='pago')
    monto = models.DecimalField(max_digits=10, decimal_places=2)
    metodo = models.CharField(max_length=30, default='SIMULADO')
    estado = models.CharField(max_length=10, choices=ESTADOS, default='APROBADO')
    referencia = models.CharField(max_length=40, blank=True)
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Pago {self.referencia} - S/ {self.monto}'
