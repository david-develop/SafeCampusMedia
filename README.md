# SafeCampus Media — Backend API

Plataforma de moderación automática de contenido NSFW para entornos académicos (colegios y universidades). Analiza
imágenes con la API de Cloudmersive antes de publicarlas.

---

## Requisitos previos

- Python 3.11 o superior
- pip

> No se necesita Docker ni base de datos externa para desarrollo local — usa SQLite por defecto.

---

## Levantar el entorno local

### 1. Clona o descarga el proyecto

```bash
cd SafeCampusMedia
```

### 2. Crea un entorno virtual e instala dependencias

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Configura las variables de entorno

```bash
# Copia el archivo de ejemplo
cp .env.example .env
```

Abre `.env` y al menos configura:

```env
CLOUDMERSIVE_API_KEY=tu_key_aqui   # Obtén una gratis en cloudmersive.com
SECRET_KEY=cualquier_string_largo_y_aleatorio
```

> Si no tienes aún la key de Cloudmersive, la API igualmente funciona — las imágenes quedarán en estado `EN_REVISION` (
> comportamiento seguro por defecto según NFR-06).

### 4. Inicia el servidor

```bash
uvicorn app.main:app --reload
```

El servidor arranca en **http://localhost:8000**

---

## Explorar y probar la API

Abre el navegador en **http://localhost:8000/docs** — verás la documentación Swagger interactiva con todos los
endpoints.

### Flujo básico de prueba

#### a) Registrar un usuario

```bash
curl -X POST http://localhost:8000/api/v1/auth/registro \
  -H "Content-Type: application/json" \
  -d '{"nombre": "Juan Pérez", "correo": "juan@campus.com", "clave": "mi_clave", "rol": "estudiante"}'
```

#### b) Iniciar sesión (obtener token JWT)

```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"correo": "juan@campus.com", "clave": "mi_clave"}'
```

Guarda el `access_token` de la respuesta.

#### c) Subir una imagen para moderación

```bash
curl -X POST http://localhost:8000/api/v1/moderacion/imagen \
  -H "Authorization: Bearer TU_TOKEN_AQUI" \
  -F "file=@/ruta/a/tu/imagen.jpg"
```

La respuesta incluye el estado (`APROBADA`, `RECHAZADA`, o `EN_REVISION`) y el score NSFW.

#### d) Ver notificaciones

```bash
curl http://localhost:8000/api/v1/moderacion/notificaciones \
  -H "Authorization: Bearer TU_TOKEN_AQUI"
```

#### e) Ver el catálogo de servicios (Service Registry)

```bash
curl http://localhost:8000/api/v1/registry/servicios
```

---

## Endpoints disponibles

| Método   | URL                                            | Descripción                           | Roles          |
|----------|------------------------------------------------|---------------------------------------|----------------|
| POST     | `/api/v1/auth/registro`                        | Registrar usuario                     | Público        |
| POST     | `/api/v1/auth/login`                           | Iniciar sesión, obtener JWT           | Público        |
| **POST** | **`/api/v1/moderacion/imagen`**                | **Subir imagen (flujo completo SOA)** | Todos          |
| GET      | `/api/v1/moderacion/notificaciones`            | Ver notificaciones                    | Todos          |
| PATCH    | `/api/v1/moderacion/notificaciones/{id}/leida` | Marcar notificación leída             | Todos          |
| GET      | `/api/v1/imagenes/{id}/estado`                 | Consultar estado de imagen            | Todos          |
| GET      | `/api/v1/imagenes/mis-imagenes`                | Mis imágenes                          | Todos          |
| GET      | `/api/v1/imagenes/revision/pendientes`         | Bandeja del docente                   | docente, admin |
| PATCH    | `/api/v1/imagenes/{id}/decision`               | Aprobar/Rechazar manualmente          | docente, admin |
| GET      | `/api/v1/registry/servicios`                   | Catálogo de servicios SOA             | Público        |
| GET      | `/api/v1/registry/servicios/{nombre}`          | Detalle de un servicio                | Público        |

---

## Arquitectura del proyecto

```
app/
├── main.py                        # Punto de entrada FastAPI
├── config.py                      # Variables de entorno (Pydantic Settings)
├── database.py                    # Placeholder DB (SQLite/PostgreSQL/MySQL)
├── dependencies.py                # Service Broker: JWT + RBAC centralizado
│
├── models/                        # Capa de datos — modelos SQLAlchemy
│   ├── usuario.py
│   ├── imagen.py
│   └── notificacion.py
│
├── schemas/                       # Validación de entrada/salida (Pydantic)
│   ├── auth.py
│   └── imagen.py
│
├── repositories/                  # Patrón Repository — acceso a BD
│   ├── usuario_repository.py
│   ├── imagen_repository.py
│   └── notificacion_repository.py
│
├── services/                      # Servicios SOA independientes
│   ├── servicio_auth.py           # FR-01: Autenticación + JWT
│   ├── servicio_image_upload.py   # FR-02: Validación de imagen
│   ├── servicio_clasificacion_nsfw.py  # FR-04: Fachada → Cloudmersive
│   ├── servicio_moderacion.py     # FR-03/05: Estados + decisión manual
│   └── servicio_notificacion.py   # FR-06: Notificaciones (Observer)
│
├── facade/
│   └── fachada_moderacion.py      # Patrón SOA #1: orquesta el flujo completo
│
├── registry/
│   └── service_registry.py        # Patrón SOA #2: catálogo de servicios
│
└── routers/                       # Endpoints HTTP (Service Broker en dependencies.py)
    ├── auth.py
    ├── moderacion.py              # Endpoint principal /api/v1/moderacion/imagen
    ├── imagenes.py                # Bandeja del docente, estados
    └── registry.py               # Catálogo SOA
```

### Patrones implementados

| Patrón                    | Dónde                            | Para qué                                         |
|---------------------------|----------------------------------|--------------------------------------------------|
| **Service Facade**        | `facade/fachada_moderacion.py`   | Orquesta los 5 servicios en un solo endpoint     |
| **Service Registry**      | `registry/service_registry.py`   | Catálogo centralizado de servicios SOA           |
| **Service Broker**        | `dependencies.py`                | JWT + RBAC centralizado para todos los endpoints |
| **Repository**            | `repositories/`                  | Abstrae el acceso a la base de datos             |
| **Observer**              | `servicio_notificacion.py`       | Notificaciones por cambio de estado              |
| **Facade (Cloudmersive)** | `servicio_clasificacion_nsfw.py` | Encapsula la API externa, protege el API key     |

### Estados de moderación (FR-03)

```
PENDIENTE → [Cloudmersive OK] → APROBADA / EN_REVISION / RECHAZADA
          → [Cloudmersive falla]  → EN_REVISION  (NFR-06: nunca publica sin verificar)
```

| Estado        | Condición                                            |
|---------------|------------------------------------------------------|
| `PENDIENTE`   | Imagen recibida, esperando clasificación             |
| `APROBADA`    | Score NSFW < 0.2 (contenido seguro)                  |
| `EN_REVISION` | Score entre 0.2 y 0.8, o Cloudmersive no disponible  |
| `RECHAZADA`   | Score NSFW ≥ 0.8 o decisión manual del docente       |

---

## Variables de entorno

| Variable                      | Default                     | Descripción                         |
|-------------------------------|-----------------------------|-------------------------------------|
| `CLOUDMERSIVE_API_KEY`        | _(vacío)_                   | Key de la API Cloudmersive (NFR-02) |
| `DATABASE_URL`                | `sqlite:///./safecampus.db` | Conexión a la base de datos         |
| `SECRET_KEY`                  | `cambia_esto_en_produccion` | Clave para firmar tokens JWT        |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60`                        | Expiración del token en minutos     |
| `NSFW_REJECT_THRESHOLD`       | `0.8`                       | Score mínimo para rechazar          |
| `NSFW_REVIEW_THRESHOLD`       | `0.2`                       | Score mínimo para revisión manual   |
| `MAX_IMAGE_SIZE_MB`           | `3.5`                       | Tamaño máximo de imagen en MB       |

---

## Notas sobre Cloudmersive

- La API NSFW consume **20 API calls por imagen**.
- El plan gratuito incluye **600 calls/mes** ≈ 30 imágenes.
- Si el API key no está configurado o la API falla, el sistema asigna `EN_REVISION` automáticamente — nunca publica
  contenido sin verificar (NFR-06).
- Obtén tu key gratuita en [cloudmersive.com](https://cloudmersive.com).
