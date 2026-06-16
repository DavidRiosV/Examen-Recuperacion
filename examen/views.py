from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.contrib.auth.models import Group

from .forms import (
    LoginForm, RegistroDirectorForm, RegistroActorForm,
    ProyectoRodajeForm, BusquedaAvanzadaForm
)
from .models import Serie, ProyectoRodaje, Usuario


def login_view(request):
    formulario = LoginForm(request.POST or None)

    if request.method == "POST" and formulario.is_valid():
        username = formulario.cleaned_data.get('username')
        password = formulario.cleaned_data.get('password')
        usuario = authenticate(request, username=username, password=password)
        if usuario is not None:
            login(request, usuario)
            messages.success(request, "Has iniciado sesión correctamente")
            return redirect('index')
        else:
            messages.error(request, "Usuario o contraseña incorrectos")

    return render(request, 'login.html', {"formulario": formulario})


def logout_view(request):
    logout(request)
    messages.success(request, "Has cerrado sesión correctamente")
    return redirect('login')


def registro_director_view(request):
    formulario = RegistroDirectorForm(request.POST or None)

    if request.method == "POST" and formulario.is_valid():
        usuario = formulario.save()
        grupo, _ = Group.objects.get_or_create(name='Directores')
        usuario.groups.add(grupo)
        messages.success(request, "Director registrado correctamente")
        return redirect('login')

    return render(request, 'registro_director.html', {"formulario": formulario})


def registro_actor_view(request):
    formulario = RegistroActorForm(request.POST or None)

    if request.method == "POST" and formulario.is_valid():
        usuario = formulario.save()
        grupo, _ = Group.objects.get_or_create(name='Actores')
        usuario.groups.add(grupo)
        messages.success(request, "Actor registrado correctamente")
        return redirect('login')

    return render(request, 'registro_actor.html', {"formulario": formulario})


def index_view(request):
    return render(request, 'index.html')


@login_required
def proyecto_crear_view(request):
    formulario = ProyectoRodajeForm(request.POST or None)

    if request.method == "POST" and formulario.is_valid():
        proyecto = formulario.save(commit=False)
        proyecto.director_responsable = request.user
        proyecto.save()
        formulario.save_m2m()
        messages.success(request, 'Proyecto creado correctamente')
        return redirect('proyecto_lista')

    return render(request, 'proyecto_crear.html', {"formulario": formulario})


@login_required
def proyecto_lista_view(request):
    if request.user.es_director:
        proyectos = ProyectoRodaje.objects.filter(
            director_responsable=request.user
        )
    else:
        proyectos = ProyectoRodaje.objects.filter(
            series__actores=request.user
        ).distinct()

    return render(request, 'proyecto_lista.html', {"proyectos": proyectos})


@login_required
def proyecto_editar_view(request, proyecto_id):
    proyecto = get_object_or_404(ProyectoRodaje, id=proyecto_id)

    if proyecto.director_responsable != request.user:
        raise PermissionDenied

    formulario = ProyectoRodajeForm(request.POST or None, instance=proyecto)

    if request.method == "POST" and formulario.is_valid():
        formulario.save()
        messages.success(request, 'Proyecto editado correctamente')
        return redirect('proyecto_lista')

    return render(request, 'proyecto_editar.html', {
        "formulario": formulario,
        "proyecto": proyecto
    })


@login_required
def proyecto_eliminar_view(request, proyecto_id):
    proyecto = get_object_or_404(ProyectoRodaje, id=proyecto_id)

    if proyecto.director_responsable != request.user:
        raise PermissionDenied 

    proyecto.delete()
    messages.success(request, 'Proyecto eliminado correctamente')
    return redirect('proyecto_lista')


@login_required
def mis_series_view(request):
    series = Serie.objects.filter(actores=request.user)  
    return render(request, 'mis_series.html', {"series": series})


@login_required
def proyecto_buscar_view(request):
    formulario = BusquedaAvanzadaForm(request.GET or None)
    proyectos = None

    if request.GET and formulario.is_valid():
        texto = formulario.cleaned_data.get('texto')
        fecha_desde = formulario.cleaned_data.get('fecha_desde')
        fecha_hasta = formulario.cleaned_data.get('fecha_hasta')
        complejidad_min = formulario.cleaned_data.get('complejidad_min')
        series = formulario.cleaned_data.get('series')
        solo_no_finalizado = formulario.cleaned_data.get('solo_no_finalizado')

        # Restricción de seguridad según rol
        if request.user.es_director:
            proyectos = ProyectoRodaje.objects.filter(
                director_responsable=request.user
            )
        else:
            proyectos = ProyectoRodaje.objects.filter(
                series__actores=request.user
            ).distinct()

        if texto:
            proyectos = proyectos.filter(
                Q(nombre__icontains=texto) | Q(descripcion__icontains=texto)
            )
        if fecha_desde:
            proyectos = proyectos.filter(fecha_inicio__gte=fecha_desde)
        if fecha_hasta:
            proyectos = proyectos.filter(fecha_inicio__lte=fecha_hasta)
        if complejidad_min is not None:
            proyectos = proyectos.filter(
                nivel_complejidad__gt=complejidad_min 
            )
        if series:
            proyectos = proyectos.filter(series__in=series).distinct()
        if solo_no_finalizado:
            proyectos = proyectos.filter(finalizado=False)

    return render(request, 'proyecto_buscar.html', {
        "formulario": formulario,
        "proyectos": proyectos
    })