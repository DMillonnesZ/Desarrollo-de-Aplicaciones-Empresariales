from rest_framework.test import APITestCase
from django.contrib.auth.models import User

from .models import Categoria, Producto


class ProductoApiTests(APITestCase):
    def setUp(self):
        self.client.force_authenticate(User.objects.create_user(username="admin", is_staff=True))
        self.cat = Categoria.objects.create(nombre='Bebidas')

    def test_precio_debe_ser_mayor_que_cero(self):
        r = self.client.post('/api/productos/', {
            'nombre': 'X', 'precio': '0', 'stock': 1, 'categoria': self.cat.pk}, format='json')
        self.assertEqual(r.status_code, 400)
        self.assertIn('precio', r.data)

    def test_busqueda_y_listado(self):
        Producto.objects.create(nombre='Capuchino', precio='9.00', stock=3, categoria=self.cat)
        r = self.client.get('/api/productos/?search=capu')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(r.data), 1)

    def test_no_se_borra_categoria_con_productos(self):
        Producto.objects.create(nombre='Capuchino', precio='9.00', stock=3, categoria=self.cat)
        r = self.client.delete(f'/api/categorias/{self.cat.pk}/')
        self.assertEqual(r.status_code, 409)
