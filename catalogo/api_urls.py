from django.urls import path

from . import api_views

app_name = 'api'

urlpatterns = [
    path('especialidades/', api_views.especialidad_lista_api, name='especialidades-lista'),
    path('prestaciones/', api_views.prestacion_lista_api, name='prestaciones-lista'),
    path('prestaciones/<int:pk>/', api_views.prestacion_detalle_api, name='prestaciones-detalle'),
]
