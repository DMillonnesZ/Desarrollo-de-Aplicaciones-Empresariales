from django.db import models


class Categoria(models.Model):
    """Semana 14, Ejercicio 2: categoría de productos de la cafetería."""
    nombre = models.CharField(max_length=80, unique=True)

    class Meta:
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class Producto(models.Model):
    """Semana 14, Ejercicio 2: producto del catálogo.

    - precio usa DecimalField (nunca float) y la regla "mayor que 0" se valida en el serializer.
    - categoria usa PROTECT: no se puede borrar una categoría que aún tiene productos.
    """
    nombre = models.CharField(max_length=100)
    precio = models.DecimalField(max_digits=8, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    activo = models.BooleanField(default=True)
    categoria = models.ForeignKey(
        Categoria, on_delete=models.PROTECT, related_name='productos'
    )

    class Meta:
        ordering = ['nombre']

    def __str__(self):
        return f'{self.nombre} (S/ {self.precio})'
