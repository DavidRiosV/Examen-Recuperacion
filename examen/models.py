from django.contrib.auth.models import AbstractUser
from django.db import models


class Usuario(AbstractUser):
    """
    Modelo de usuario personalizado único para ambos roles.
    Los roles se gestionan mediante Grupos de Django (Directores / Actores).
    """
    licencia_direccion = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text="Obligatorio solo para Directores (Código Sindicato)"
    )

    def __str__(self):
        return self.username

    @property
    def es_director(self):
        return self.groups.filter(name='Directores').exists()

    @property
    def es_actor(self):
        return self.groups.filter(name='Actores').exists()


class Serie(models.Model):
    """
    El campo fecha_estreno es obligatorio para la validación del Bloque 3.
    La relación ManyToMany con actores permite el filtro del Bloque 4.
    """
    nombre = models.CharField(max_length=100)
    fecha_estreno = models.DateField()
    actores = models.ManyToManyField(
        Usuario,
        blank=True,
        related_name='series',
        help_text="Actores asignados al elenco de esta serie"
    )

    def __str__(self):
        return self.nombre


class Estudio(models.Model):
    nombre = models.CharField(max_length=100)
    apto_para_proyectos = models.BooleanField()

    def __str__(self):
        return self.nombre


class ProyectoRodaje(models.Model):
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField()
    estudio = models.ForeignKey(Estudio, on_delete=models.CASCADE)
    series = models.ManyToManyField(Serie)
    nivel_complejidad = models.IntegerField()
    fecha_inicio = models.DateField()
    fecha_fin_estimada = models.DateField()
    finalizado = models.BooleanField(default=False)
    director_responsable = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        related_name='proyectos_dirigidos'
    )

    def __str__(self):
        return self.nombre