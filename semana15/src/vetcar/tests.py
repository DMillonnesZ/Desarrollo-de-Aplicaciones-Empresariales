from django.test import TestCase

# Create your tests here.


# ---------------------------------------------------------------------------
# Semana 14 (Parte 2): registrar-receta con reglas de negocio en el servidor.
# ---------------------------------------------------------------------------
from datetime import date
from decimal import Decimal

from rest_framework.test import APITestCase
from django.contrib.auth.models import User

from .models import (
    Consulta, Dueno, Especie, Mascota, Medicamento, Raza, Veterinario,
)


class RegistrarRecetaApiTests(APITestCase):
    def setUp(self):
        self.client.force_authenticate(User.objects.create_user(username="admin", is_staff=True))
        especie = Especie.objects.create(nombre='Perro')
        raza = Raza.objects.create(nombre='Labrador', especie=especie)
        dueno = Dueno.objects.create(nombre='Carlos', dni='12345678', activo=True)
        mascota = Mascota.objects.create(nombre='Firulais', sexo='M', dueno=dueno, raza=raza, activo=True)
        vet = Veterinario.objects.create(
            nombre='Ana', colegiatura='CMVP-12345', activo=True, fecha_ingreso=date(2020, 1, 1))
        from django.utils import timezone
        self.consulta = Consulta.objects.create(
            mascota=mascota, veterinario=vet, fecha=timezone.now(), motivo='Control',
            estado='PENDIENTE', costo=Decimal('40.00'))
        self.med = Medicamento.objects.create(nombre='Ivermectina', stock=5, precio_unitario=Decimal('8.90'))

    def url(self):
        return f'/api/consultas/{self.consulta.pk}/registrar-receta/'

    def test_receta_con_stock_201_descuenta_y_recalcula_costo(self):
        r = self.client.post(self.url(), {'medicamento': self.med.pk, 'cantidad': 3, 'dosis': '1 al día'}, format='json')
        self.assertEqual(r.status_code, 201)
        self.med.refresh_from_db(); self.consulta.refresh_from_db()
        self.assertEqual(self.med.stock, 2)
        self.assertEqual(self.consulta.costo, Decimal('66.70'))

    def test_stock_insuficiente_400_sin_cambios(self):
        r = self.client.post(self.url(), {'medicamento': self.med.pk, 'cantidad': 50, 'dosis': 'x'}, format='json')
        self.assertEqual(r.status_code, 400)
        self.med.refresh_from_db(); self.consulta.refresh_from_db()
        self.assertEqual(self.med.stock, 5)
        self.assertEqual(self.consulta.costo, Decimal('40.00'))
        self.assertEqual(self.consulta.detalles_receta.count(), 0)

    def test_precio_unitario_cero_400_en_medicamento(self):
        r = self.client.post('/api/medicamentos/', {'nombre': 'Z', 'stock': 1, 'precio_unitario': '0'}, format='json')
        self.assertEqual(r.status_code, 400)
