# Ejecutar desde src: python manage.py shell -c "exec(open('seed_lab15.py', encoding='utf-8').read())"
from getpass import getpass
from decimal import Decimal
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from catalogo.models import Categoria, Producto
from pedidos.models import Cliente, Pedido, DetallePedido

clave = getpass('Contraseña de prueba para las tres cuentas (mínimo 10 caracteres): ')
if len(clave) < 10:
    raise ValueError('Usa al menos 10 caracteres.')
if User.objects.filter(username__in=['lucia', 'mario', 'adminlab']).exists():
    raise ValueError('Ya hay cuentas de la práctica. Usa una BD nueva o conserva las claves anteriores.')
exec(open('seed_tienda.py', encoding='utf-8').read())
for nombre, correo, username in [('Lucía Paredes','lucia@correo.com','lucia'), ('Mario Vega','mario@correo.com','mario')]:
    usuario = User.objects.create_user(username=username, email=correo, password=clave)
    cliente, _ = Cliente.objects.get_or_create(correo=correo, defaults={'nombre': nombre})
    cliente.usuario = usuario
    cliente.save(update_fields=['usuario'])
    for producto in Producto.objects.order_by('id')[:2]:
        pedido = Pedido.objects.create(cliente=cliente, total=producto.precio)
        DetallePedido.objects.create(pedido=pedido, producto=producto, cantidad=1, precio_unitario=producto.precio)
        print(f'{username}: pedido ID={pedido.pk}, total={pedido.total}')
User.objects.create_user(username='adminlab', password=clave, is_staff=True)
print('Autenticación correcta:', authenticate(username='lucia', password=clave))
print('Autenticación incorrecta:', authenticate(username='lucia', password='incorrecta'))
print('Usuarios de prueba: lucia, mario, adminlab')
print('Productos:', list(Producto.objects.values_list('id','nombre','precio')))
