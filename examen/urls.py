from django.urls import path
from . import views

urlpatterns = [
    path('', views.index_view, name='index'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('registro/director/', views.registro_director_view, name='registro_director'),
    path('registro/actor/', views.registro_actor_view, name='registro_actor'),
    path('proyecto/', views.proyecto_lista_view, name='proyecto_lista'),
    path('proyecto/crear/', views.proyecto_crear_view, name='proyecto_crear'),
    path('proyecto/editar/<int:proyecto_id>/', views.proyecto_editar_view, name='proyecto_editar'),
    path('proyecto/eliminar/<int:proyecto_id>/', views.proyecto_eliminar_view, name='proyecto_eliminar'),
    path('mis-series/', views.mis_series_view, name='mis_series'),
    path('proyecto/buscar/', views.proyecto_buscar_view, name='proyecto_buscar'),
]