from contextlib import ExitStack
from unittest.mock import patch

from django.conf import settings
from django.contrib.auth.models import Group, User
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework.permissions import IsAuthenticated

from .api_views import (
    PermisoEspecialidad, PermisoPrestacion, especialidad_lista_api,
    prestacion_detalle_api, prestacion_lista_api,
)
from .models import Especialidad, Prestacion


@override_settings(STORAGES={
    'default': {'BACKEND': 'django.core.files.storage.InMemoryStorage'},
    'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'},
})
class Evaluacion4APITest(TestCase):
    def setUp(self):
        call_command('poblar_datos')
        self.client_api = APIClient()
        self.especialidad = Especialidad.objects.first()

    def test_admin_en_espanol_es_es(self):
        self.assertEqual(settings.LANGUAGE_CODE, 'es-es')

    def test_usuarios_y_grupo_limitado(self):
        admin = User.objects.get(username='admin')
        operador = User.objects.get(username='operador')
        grupo = Group.objects.get(name='Operadores_Consulta')

        self.assertTrue(admin.is_superuser)
        self.assertFalse(operador.is_superuser)
        self.assertTrue(operador.groups.filter(pk=grupo.pk).exists())
        self.assertEqual(grupo.permissions.count(), 2)

    def test_api_crud_completo_json(self):
        # GET lista
        res_get = self.client_api.get('/api/prestaciones/')
        self.assertEqual(res_get.status_code, 200)
        self.assertGreaterEqual(len(res_get.json()), 1)

        # POST crear
        payload = {
            'especialidad': self.especialidad.pk,
            'codigo': 'API-001',
            'nombre': 'Examen API Prueba',
            'descripcion': 'Creado mediante POST en la API RESTful.',
            'arancel': 19990,
            'duracion_minutos': 15,
            'cupos_diarios': 8,
            'estado': 'DISPONIBLE',
            'activo': True,
        }
        res_post = self.client_api.post('/api/prestaciones/', payload, format='json')
        self.assertEqual(res_post.status_code, 201)
        pk = res_post.json()['id']

        # PUT actualizar
        payload['nombre'] = 'Examen API Actualizado'
        res_put = self.client_api.put(f'/api/prestaciones/{pk}/', payload, format='json')
        self.assertEqual(res_put.status_code, 200)
        self.assertEqual(res_put.json()['nombre'], 'Examen API Actualizado')

        # DELETE eliminar
        res_del = self.client_api.delete(f'/api/prestaciones/{pk}/')
        self.assertEqual(res_del.status_code, 200)
        self.assertFalse(Prestacion.objects.filter(pk=pk).exists())

    def test_jwt_emite_token_valido(self):
        res = self.client_api.post(
            '/api/token/',
            {'username': 'admin', 'password': 'Admin12345!'},
            format='json',
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertIn('access', data)
        self.assertIn('refresh', data)

    def test_frontend_cliente_api_responde(self):
        res = self.client.get(reverse('catalogo:cliente_api'))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, '/api/prestaciones/')

    def test_permisos_para_demostracion_en_clase(self):
        prestacion = Prestacion.objects.first()
        detalle = f'/api/prestaciones/{prestacion.pk}/'
        with ExitStack() as stack:
            for vista, permiso in (
                (especialidad_lista_api, PermisoEspecialidad),
                (prestacion_lista_api, PermisoPrestacion),
                (prestacion_detalle_api, PermisoPrestacion),
            ):
                stack.enter_context(patch.object(vista.cls, 'permission_classes', [IsAuthenticated, permiso]))

            self.assertEqual(self.client_api.get('/api/prestaciones/').status_code, 401)
            self.assertEqual(self.client_api.get('/api/especialidades/').status_code, 401)
            self.client_api.credentials(HTTP_AUTHORIZATION='Bearer invalido')
            self.assertEqual(self.client_api.get('/api/prestaciones/').status_code, 401)

            token = self.client_api.post('/api/token/', {
                'username': 'operador', 'password': 'Operador12345!',
            }, format='json').json()['access']
            self.client_api.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
            self.assertEqual(self.client_api.get('/api/especialidades/').status_code, 200)
            self.assertEqual(self.client_api.get('/api/prestaciones/').status_code, 200)
            self.assertEqual(self.client_api.get(detalle).status_code, 200)
            self.assertEqual(self.client_api.post('/api/prestaciones/', {}, format='json').status_code, 403)
            self.assertEqual(self.client_api.put(detalle, {}, format='json').status_code, 403)
            self.assertEqual(self.client_api.patch(detalle, {}, format='json').status_code, 403)
            self.assertEqual(self.client_api.delete(detalle).status_code, 403)

            token = self.client_api.post('/api/token/', {
                'username': 'admin', 'password': 'Admin12345!',
            }, format='json').json()['access']
            self.client_api.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
            self.assertEqual(self.client_api.patch(detalle, {'nombre': 'Actualizada'}, format='json').status_code, 200)
            payload = {
                'especialidad': self.especialidad.pk, 'codigo': 'PROTEGIDA-1',
                'nombre': 'Prueba protegida', 'descripcion': 'Prueba', 'arancel': 1000,
            }
            creada = self.client_api.post('/api/prestaciones/', payload, format='json')
            self.assertEqual(creada.status_code, 201)
            url = f"/api/prestaciones/{creada.json()['id']}/"
            payload['nombre'] = 'Prueba modificada'
            self.assertEqual(self.client_api.put(url, payload, format='json').status_code, 200)
            self.assertEqual(self.client_api.delete(url).status_code, 200)
