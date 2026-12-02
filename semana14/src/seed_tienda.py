# Semana 14: datos de prueba de la cafetería. Uso (desde src/):  python manage.py shell < seed_tienda.py
from catalogo.models import Categoria, Producto
from pedidos.models import Cliente

bebidas, _ = Categoria.objects.get_or_create(nombre='Bebidas')
postres, _ = Categoria.objects.get_or_create(nombre='Postres')
for nombre, precio, stock, cat in [
    ('Café americano', '6.50', 40, bebidas),
    ('Capuchino', '9.00', 30, bebidas),
    ('Jugo de naranja', '7.50', 25, bebidas),
    ('Cheesecake', '12.00', 10, postres),
    ('Brownie', '8.00', 15, postres),
]:
    Producto.objects.get_or_create(
        nombre=nombre, defaults=dict(precio=precio, stock=stock, categoria=cat))

Cliente.objects.get_or_create(correo='lucia@correo.com', defaults=dict(nombre='Lucía Paredes'))
Cliente.objects.get_or_create(correo='mario@correo.com', defaults=dict(nombre='Mario Vega'))
print('Categorías:', Categoria.objects.count(), '| Productos:', Producto.objects.count(),
      '| Clientes:', Cliente.objects.count())
