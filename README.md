# SaludVital – API RESTful con DjangoRestFramework y JWT (Evaluación Sumativa N° 4)

## Ficha del proyecto

| Campo | Detalle |
|---|---|
| **Plataforma** | SaludVital (Centro de atención médica ambulatoria) |
| **Asignatura** | Programación Back End (TI3041) – Evaluación Sumativa N° 4 (30%) |
| **Docente** | Luis Arriagada Cerda |
| **Integrante** | Benjamín Rivas Bustos |
| **Base** | Refinamiento de la Evaluación Sumativa N° 3 (`Especialidad` y `Prestacion`) |

## Cumplimiento de la pauta

1. **Administrador personalizado en español (`es-ES`)**:
   - `LANGUAGE_CODE = 'es-es'` en `config/settings.py`.
   - Bienvenida y títulos personalizados en `catalogo/admin.py`.
   - Superusuario `admin` para gestionar modelos.
2. **Gestión de usuarios y grupo sin privilegios**:
   - Grupo `Operadores_Consulta` con permisos limitados (solo lectura: `view_prestacion` y `view_especialidad`).
   - Usuario `operador` (`is_superuser=False`, perteneciente a `Operadores_Consulta`).
3. **API RESTful con DjangoRestFramework**:
   - Serializadores en `catalogo/serializer.py` (`EspecialidadSerializer`, `PrestacionSerializer`).
   - Vistas con `@api_view` en `catalogo/api_views.py`.
   - Rutas en `catalogo/api_urls.py` y `config/urls.py`:
     - `GET /api/especialidades/`
     - `GET /api/prestaciones/` y `POST /api/prestaciones/`
     - `GET /api/prestaciones/<id>/`, `PUT /api/prestaciones/<id>/`, `PATCH /api/prestaciones/<id>/` y `DELETE /api/prestaciones/<id>/`
4. **Autenticación JWT (`djangorestframework-simplejwt`)**:
   - Endpoints: `POST /api/token/` y `POST /api/token/refresh/`.
   - **Nota revisión en clases (ítem 4.2)**: las vistas en `catalogo/api_views.py` se entregan sin los decoradores de permisos activos; se descomentan durante la revisión. Una vez activados, exigen JWT o sesión y comprueban los permisos del grupo.
5. **Consumo desde Front End**:
   - Interfaz en `/cliente-api/` (`templates/catalogo/cliente_api.html`) que consume `GET`, `POST`, `PUT` y `DELETE` mediante `fetch()` y permite solicitar/adjuntar el token JWT (`Authorization: Bearer <token>`).

## Instalación y ejecución (Windows / PowerShell)

**Forma rápida:** doble clic en `iniciar.py` (o `python iniciar.py` en la terminal). Crea el entorno virtual, instala las dependencias, copia `.env`, aplica las migraciones, carga los datos de ejemplo y abre el servidor. Las siguientes veces solo inicia el servidor.

Funciona con Python 3.8 a 3.14: `requirements.txt` usa rangos de versiones y pip elige las compatibles (Django 4.2 en Python 3.8–3.9; Django 5.2 desde Python 3.10). Probado con Python 3.14.

**Forma manual:**

```powershell
# 1. Crear y activar entorno virtual
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Variables de entorno
Copy-Item .env.example .env

# 4. Migraciones y datos iniciales
python manage.py migrate
python manage.py poblar_datos

# 5. Ejecutar servidor
python manage.py runserver
```

- Catálogo web: <http://127.0.0.1:8000/>
- Cliente Front End API: <http://127.0.0.1:8000/cliente-api/>
- API RESTful: <http://127.0.0.1:8000/api/prestaciones/>
- Token JWT: <http://127.0.0.1:8000/api/token/>
- Panel Admin (es-ES): <http://127.0.0.1:8000/admin/>

## Credenciales de prueba (desarrollo)

Son credenciales conocidas para la demostración local. No corresponden a un despliegue público.

| Usuario | Contraseña | Tipo / Grupo |
|---|---|---|
| `admin` | `Admin12345!` | Superusuario |
| `operador` | `Operador12345!` | Usuario sin privilegios de superusuario (Grupo `Operadores_Consulta`) |
| `paciente` | `Paciente12345!` | Usuario paciente estándar |

## Guía breve para la presentación

1. Ejecutar las migraciones y `poblar_datos` siguiendo los pasos de instalación. Ingresar al panel `/admin/` como `admin`, mostrar el idioma, la bienvenida y los modelos. Ingresar como `operador` para mostrar que su grupo solo tiene permisos de consulta.
2. En `/cliente-api/`, listar prestaciones y demostrar creación, edición y eliminación. También se pueden consultar las rutas `/api/` con el navegador de Django REST Framework o con Postman.
3. Para la revisión del punto 4.2, abrir `catalogo/api_views.py` y descomentar las tres líneas `@permission_classes(...)` ubicadas debajo de cada `@api_view`. Guardar el archivo y reiniciar el servidor si no se recarga automáticamente. Esto activa tanto `IsAuthenticated` como la comprobación de permisos del modelo.
4. Sin una sesión de Django ni token, consultar `/api/prestaciones/`: debe responder **401**. En el cliente de la API, obtener un token como `operador`: puede consultar especialidades y prestaciones, pero crear, modificar o eliminar debe responder **403**. Obtener un token como `admin`: puede realizar el CRUD. Para comprobar el 401 sin interferencia de una sesión previa del administrador, cerrar sesión o usar una ventana privada.
5. Para volver al estado solicitado para la entrega, comentar nuevamente las tres líneas. Mientras estén comentadas, la API acepta solicitudes anónimas y no debe exponerse a internet.

El comando `poblar_datos` crea los usuarios y las claves de ejemplo únicamente si aún no existen. Si ya existían, conserva sus claves y puede ser necesario usar las credenciales configuradas previamente.

## Pruebas automatizadas

```powershell
python manage.py test
```

Las pruebas de carga de datos utilizan almacenamiento de imágenes en memoria y no escriben archivos en `media/`.
