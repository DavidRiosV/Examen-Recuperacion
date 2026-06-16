from django.contrib import admin
from .models import Usuario, Serie, ProyectoRodaje, Estudio

admin.site.register(Usuario)
admin.site.register(Estudio)
admin.site.register(Serie)
admin.site.register(ProyectoRodaje)