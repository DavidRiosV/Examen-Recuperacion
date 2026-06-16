from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Usuario, Serie, Estudio, ProyectoRodaje
import datetime


class LoginForm(forms.Form):
    username = forms.CharField(
        label="Usuario",
        required=True
    )
    password = forms.CharField(
        label="Contraseña",
        required=True,
        widget=forms.PasswordInput()
    )


class RegistroDirectorForm(UserCreationForm):
    licencia_direccion = forms.CharField(
        label="Código de Licencia de Dirección (Sindicato)",
        required=True,
        max_length=50
    )

    class Meta:
        model = Usuario  
        fields = ['username', 'email', 'licencia_direccion', 'password1', 'password2']


class RegistroActorForm(UserCreationForm):

    class Meta:
        model = Usuario  
        fields = ['username', 'email', 'password1', 'password2']


class ProyectoRodajeForm(forms.ModelForm):

    estudio = forms.ModelChoiceField(
        queryset=Estudio.objects.filter(apto_para_proyectos=True),
        label="Estudio"
    )

    class Meta:
        model = ProyectoRodaje
        fields = [
            'nombre',
            'descripcion',
            'estudio',
            'series',
            'nivel_complejidad',
            'fecha_inicio',
            'fecha_fin_estimada',
            'finalizado',
        ]
        widgets = {
            'fecha_inicio': forms.SelectDateWidget(),
            'fecha_fin_estimada': forms.SelectDateWidget(),
            'descripcion': forms.Textarea(),
        }

    def clean(self):
        super().clean()

        nombre = self.cleaned_data.get('nombre')
        descripcion = self.cleaned_data.get('descripcion')
        estudio = self.cleaned_data.get('estudio')
        series = self.cleaned_data.get('series')
        nivel_complejidad = self.cleaned_data.get('nivel_complejidad')
        fecha_inicio = self.cleaned_data.get('fecha_inicio')
        fecha_fin_estimada = self.cleaned_data.get('fecha_fin_estimada')

        # Validacion 1: Nombre único
        if nombre:
            proyectoExistente = ProyectoRodaje.objects.filter(nombre=nombre).first()
            if proyectoExistente is not None:
                if not self.instance.pk or proyectoExistente.id != self.instance.id:
                    self.add_error('nombre', 'Ya existe un proyecto con ese nombre')

        # Validacion 2: Descripción mínimo 100 caracteres
        if descripcion and len(descripcion) < 100:
            self.add_error('descripcion', 'La descripción debe tener al menos 100 caracteres')

        # Validacion 3: Estudio apto (doble seguridad aunque el queryset ya filtra)
        if estudio and not estudio.apto_para_proyectos:
            self.add_error('estudio', 'El estudio no es apto para proyectos')

        # Validacion 4: Antigüedad de la serie (mínimo 6 meses desde estreno)
        if series:
            fecha_limite = datetime.date.today() - datetime.timedelta(days=6*30)
            for serie in series:
                if serie.fecha_estreno > fecha_limite:
                    self.add_error(
                        'series',
                        f'La serie "{serie.nombre}" no tiene al menos 6 meses de antigüedad'
                    )

        # Validacion 5: Nivel de complejidad estrictamente entre 0 y 10
        if nivel_complejidad is not None:
            if nivel_complejidad < 0 or nivel_complejidad > 10:
                self.add_error('nivel_complejidad', 'El nivel de complejidad debe estar entre 0 y 10')

        # Validacion 6: fecha_inicio anterior a fecha_fin_estimada
        if fecha_inicio and fecha_fin_estimada:
            if fecha_inicio >= fecha_fin_estimada:
                self.add_error('fecha_inicio', 'La fecha de inicio debe ser anterior a la fecha de fin estimada')

        # Validacion 7: fecha_fin_estimada igual o posterior a hoy 
        if fecha_fin_estimada:
            if fecha_fin_estimada < datetime.date.today():
                self.add_error('fecha_fin_estimada', 'La fecha de fin estimada debe ser igual o posterior a hoy')

        return self.cleaned_data


class BusquedaAvanzadaForm(forms.Form):

    texto = forms.CharField(
        label="Texto en nombre o descripción",
        required=False
    )

    fecha_desde = forms.DateField(
        label="Fecha programada desde",
        required=False,
        widget=forms.SelectDateWidget(years=range(2020, 2030))
    )

    fecha_hasta = forms.DateField(
        label="Fecha programada hasta",
        required=False,
        widget=forms.SelectDateWidget(years=range(2020, 2030))
    )

    complejidad_min = forms.IntegerField(  
        label="Nivel de complejidad mayor a",
        required=False
    )

    series = forms.ModelMultipleChoiceField(
        queryset=Serie.objects.all(),
        label="Series",
        required=False,
        widget=forms.CheckboxSelectMultiple()
    )

    solo_no_finalizado = forms.BooleanField(
        label="Solo proyectos no finalizados",
        required=False
    )

    def clean(self):
        super().clean()

        texto = self.cleaned_data.get('texto')
        fecha_desde = self.cleaned_data.get('fecha_desde')
        fecha_hasta = self.cleaned_data.get('fecha_hasta')
        complejidad_min = self.cleaned_data.get('complejidad_min')
        series = self.cleaned_data.get('series')
        solo_no_finalizado = self.cleaned_data.get('solo_no_finalizado')

        # Validacion: al menos un campo relleno
        if not any([texto, fecha_desde, fecha_hasta, complejidad_min, series, solo_no_finalizado]):
            self.add_error('texto', 'Debes introducir al menos un valor para buscar')

        # Validacion: coherencia de fechas
        if fecha_desde and fecha_hasta:
            if fecha_hasta < fecha_desde:
                self.add_error('fecha_hasta', 'La fecha hasta debe ser mayor que la fecha desde')

        return self.cleaned_data