from decimal import Decimal
from django.contrib.auth.models import User
from rest_framework.test import APITestCase
from rest_framework.authtoken.models import Token
from catalogo.models import Categoria, Producto
from .models import Cliente, Pedido


class SeguridadCafeTests(APITestCase):
    def setUp(self):
        self.a = User.objects.create_user('lucia', password='SoloPruebas!123')
        self.b = User.objects.create_user('mario', password='SoloPruebas!123')
        self.admin = User.objects.create_user('adminlab', is_staff=True)
        self.ca = Cliente.objects.create(nombre='Lucia', correo='a@example.test', usuario=self.a)
        cb = Cliente.objects.create(nombre='Mario', correo='b@example.test', usuario=self.b)
        self.ajeno = Pedido.objects.create(cliente=cb, total=8)
        self.propio = Pedido.objects.create(cliente=self.ca, total=5)
        cat = Categoria.objects.create(nombre='Bebidas')
        self.producto = Producto.objects.create(nombre='Cafe', precio='6.50', stock=10, categoria=cat)

    def token(self, user):
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + Token.objects.create(user=user).key)

    def test_login_y_sin_token(self):
        self.assertEqual(self.client.get('/api/pedidos/').status_code, 401)
        r = self.client.post('/api/login/', {'username': 'lucia', 'password': 'SoloPruebas!123'}, format='json')
        self.assertEqual(r.status_code, 200)
        self.assertIn('token', r.data)
        self.assertEqual(self.client.post('/api/login/', {'username':'lucia','password':'mal'}, format='json').status_code, 400)

    def test_permisos_catalogo(self):
        self.assertEqual(self.client.get('/api/productos/').status_code, 200)
        payload = {'nombre':'Nuevo', 'precio':'4.00', 'stock':3, 'categoria':self.producto.categoria_id}
        self.assertEqual(self.client.post('/api/productos/', payload, format='json').status_code, 401)
        self.token(self.a)
        self.assertEqual(self.client.post('/api/productos/', payload, format='json').status_code, 403)
        self.assertEqual(self.client.patch(f'/api/productos/{self.producto.pk}/', {'stock':5}, format='json').status_code, 403)
        self.assertEqual(self.client.delete(f'/api/productos/{self.producto.pk}/').status_code, 403)
        self.token(self.admin)
        self.assertEqual(self.client.post('/api/productos/', payload, format='json').status_code, 201)

    def test_pedidos_propios(self):
        self.token(self.a)
        r = self.client.get('/api/pedidos/')
        self.assertEqual([p['id'] for p in r.data], [self.propio.pk])
        self.assertEqual(self.client.get(f'/api/pedidos/{self.ajeno.pk}/').status_code, 404)
        self.token(self.admin)
        self.assertEqual(len(self.client.get('/api/pedidos/').data), 2)

    def test_validacion_y_total(self):
        self.token(self.a)
        url = '/api/pedidos/crear/'
        for cantidad in (0, 21, 11):
            self.assertEqual(self.client.post(url, {'producto':self.producto.pk,'cantidad':cantidad}, format='json').status_code, 400)
        self.assertEqual(self.client.post(url, {'producto':999999,'cantidad':1}, format='json').status_code, 400)
        self.producto.activo = False
        self.producto.save()
        self.assertEqual(self.client.post(url, {'producto':self.producto.pk,'cantidad':1}, format='json').status_code, 400)
        self.producto.activo = True
        self.producto.save()
        r = self.client.post(url, {'producto':self.producto.pk,'cantidad':2,'total':'0.01','cliente':999}, format='json')
        self.assertEqual(r.status_code, 201)
        self.assertEqual(Decimal(r.data['total']), Decimal('13.00'))
        self.assertEqual(Pedido.objects.get(pk=r.data['id']).cliente, self.ca)
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.stock, 8)
