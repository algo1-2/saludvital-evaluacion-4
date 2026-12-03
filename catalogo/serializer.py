from rest_framework import serializers

from .models import Especialidad, Prestacion


class EspecialidadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Especialidad
        fields = ['id', 'nombre', 'descripcion', 'icono', 'activa']


class PrestacionSerializer(serializers.ModelSerializer):
    especialidad_nombre = serializers.CharField(source='especialidad.nombre', read_only=True)
    estado_display = serializers.CharField(source='get_estado_display', read_only=True)

    class Meta:
        model = Prestacion
        fields = [
            'id',
            'especialidad',
            'especialidad_nombre',
            'codigo',
            'slug',
            'nombre',
            'descripcion',
            'requisitos',
            'arancel',
            'duracion_minutos',
            'cupos_diarios',
            'estado',
            'estado_display',
            'activo',
            'creado',
            'actualizado',
        ]
        read_only_fields = ['id', 'slug', 'creado', 'actualizado']
