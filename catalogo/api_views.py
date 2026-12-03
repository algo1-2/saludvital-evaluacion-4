from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import BasePermission, IsAuthenticated
from rest_framework.response import Response

from .models import Especialidad, Prestacion
from .serializer import EspecialidadSerializer, PrestacionSerializer


class PermisoEspecialidad(BasePermission):
    def has_permission(self, request, view):
        return request.user.has_perm('catalogo.view_especialidad')


class PermisoPrestacion(BasePermission):
    def has_permission(self, request, view):
        permisos = {
            'GET': 'view', 'HEAD': 'view', 'OPTIONS': 'view',
            'POST': 'add', 'PUT': 'change', 'PATCH': 'change', 'DELETE': 'delete',
        }
        permiso = permisos.get(request.method)
        return bool(permiso and request.user.has_perm(f'catalogo.{permiso}_prestacion'))


@api_view(['GET'])
# @permission_classes([IsAuthenticated, PermisoEspecialidad])  # Activar en la revisión.
def especialidad_lista_api(request):
    especialidades = Especialidad.objects.filter(activa=True)
    serializer = EspecialidadSerializer(especialidades, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['GET', 'POST'])
# @permission_classes([IsAuthenticated, PermisoPrestacion])  # Activar en la revisión.
def prestacion_lista_api(request):
    if request.method == 'GET':
        prestaciones = Prestacion.objects.select_related('especialidad').all()
        serializer = PrestacionSerializer(prestaciones, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    serializer = PrestacionSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
# @permission_classes([IsAuthenticated, PermisoPrestacion])  # Activar en la revisión.
def prestacion_detalle_api(request, pk):
    prestacion = get_object_or_404(Prestacion.objects.select_related('especialidad'), pk=pk)

    if request.method == 'GET':
        serializer = PrestacionSerializer(prestacion)
        return Response(serializer.data, status=status.HTTP_200_OK)

    if request.method in ('PUT', 'PATCH'):
        serializer = PrestacionSerializer(
            prestacion,
            data=request.data,
            partial=(request.method == 'PATCH'),
        )
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    prestacion.delete()
    return Response(
        {'mensaje': f'Prestación {prestacion.codigo} eliminada correctamente.'},
        status=status.HTTP_200_OK,
    )
