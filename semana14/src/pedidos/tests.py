from decimal import Decimal

from rest_framework.test import APITestCase

from catalogo.models import Categoria, Producto

from .models import Cliente, Pedido


class CrearPedidoTests(APITestCase):
    def setUp(self):
        cat = Categoria.objects.create(nombre='Bebidas')
        self.p1 = Producto.objects.create(nombre='Café', precio='6.50', stock=10, categoria=cat)
        self.p2 = Producto.objects.create(nombre='Brownie', precio='8.00', stock=2, categoria=cat)
        self.cliente = Cliente.objects.create(nombre='Lucía', correo='l@c.com')

    def test_pedido_con_stock_suficiente_201(self):
        r = self.client.post('/api/pedidos/crear/', {
            'cliente': self.cliente.pk,
            'items': [{'producto': self.p1.pk, 'cantidad': 2}, {'producto': self.p2.pk, 'cantidad': 1}],
        }, format='json')
        self.assertEqual(r.status_code, 201)
        self.assertEqual(Decimal(r.data['total']), Decimal('21.00'))  # calculado en el servidor
        self.assertEqual(r.data['estado'], 'PAGADO')
        self.p1.refresh_from_db()
        self.assertEqual(self.p1.stock, 8)

    def test_stock_insuficiente_400_y_rollback(self):
        # El primer ítem sí alcanza, el segundo no: debe revertirse TODO.
        r = self.client.post('/api/pedidos/crear/', {
            'cliente': self.cliente.pk,
            'items': [{'producto': self.p1.pk, 'cantidad': 3}, {'producto': self.p2.pk, 'cantidad': 5}],
        }, format='json')
        self.assertEqual(r.status_code, 400)
        self.p1.refresh_from_db(); self.p2.refresh_from_db()
        self.assertEqual((self.p1.stock, self.p2.stock), (10, 2))
        self.assertEqual(Pedido.objects.count(), 0)

    def test_el_precio_enviado_por_el_navegador_se_ignora(self):
        r = self.client.post('/api/pedidos/crear/', {
            'cliente': self.cliente.pk,
            'items': [{'producto': self.p1.pk, 'cantidad': 1, 'precio': '0.01'}],
        }, format='json')
        self.assertEqual(r.status_code, 201)
        self.assertEqual(Decimal(r.data['total']), Decimal('6.50'))
