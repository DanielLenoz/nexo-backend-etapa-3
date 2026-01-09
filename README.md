# Nexo — Backend (Proyecto de Politécnico de la Suramericana) ✅

<img width="1347" height="718" alt="image" src="https://github.com/user-attachments/assets/5cb9dce9-b261-4dd4-9d02-42f8e76ad940" />

**Descripción breve**

Nexo es una red social educativa creada como proyecto de aprendizaje en el Politécnico de la Suramericana. Este repositorio contiene la parte **backend** del proyecto: una API RESTful construida con Flask y SQLAlchemy para gestionar usuarios, amistades, posts, likes, comentarios y compartidos. El objetivo principal fue practicar y demostrar competencias en desarrollo web backend, diseño de APIs seguras y buenas prácticas de ingeniería.

---

## 🔧 Tecnologías y herramientas

- **Python 3.11+**
- **Flask** (micro-framework web)
- **SQLAlchemy** (ORM)
- **Alembic** (migraciones de base de datos)
- **MySQL** (compatible, vía pymysql)
- **Argon2** (hashing de contraseñas)
- JWT para autenticación basada en tokens

---

## 🚀 Características principales

- Registro, login y logout con control de políticas de contraseñas y verificación de edad (>= 18)
- Endpoints para gestionar perfil de usuario (ver/editar/avatares)
- Gestión de amistades: solicitar, aceptar, rechazar, eliminar
- Publicaciones: likes, comentarios y compartidos entre amigos
- Endpoint de interacciones personales (likes, comentarios, shares) con paginación
- Subida y validación de avatar con límites de tamaño y tipos permitidos
- Seguridad: autenticación por JWT y decorador `@auth_required`

---

## 📁 Estructura destacada

- `app/routes/` → rutas y controladores (auth, users, friends, posts, interactions, etc.)
- `app/models/` → modelos SQLAlchemy para User, Post, Comment, Like, Share, Friendship
- `app/security.py` → manejo de contraseñas, JWT y decorador de autenticación
- `config.py` → variables y configuración por ambiente
- `alembic/` → migraciones de base de datos

---

## ⚙️ Variables de entorno (mínimas)

Antes de ejecutar, exporta las variables necesarias (ejemplo):

```bash
export MYSQL_USER=nexo
export MYSQL_PASSWORD=nexo_pwd
export MYSQL_DB=nexo_dev
export MYSQL_HOST=127.0.0.1
export MYSQL_PORT=3306
export JWT_SECRET=un_secreto_seguro
export CORS_ORIGINS=*
export UPLOAD_ROOT=uploads
```

---

## 🏁 Instalación y ejecución local

1. Crear y activar entorno virtual:

```bash
python -m venv .venv
source .venv/bin/activate
```

2. Instalar dependencias:

```bash
pip install -r requirements.txt
```

3. Ejecutar migraciones:

```bash
alembic upgrade head
```

4. Ejecutar la app:

```bash
python wsgi.py
```

La API quedará disponible por defecto en `http://127.0.0.1:5000`.

---

## 📬 Endpoints principales (resumen)

- POST `/auth/register` — Registrar usuario
- POST `/auth/login` — Login y obtención de `access_token`
- POST `/auth/logout` — Logout (respuesta simple)

- GET `/users/me` — Obtener perfil del usuario autenticado
- PATCH `/users/me` — Actualizar perfil
- PATCH `/users/me/avatar` — Subir avatar (multipart form)
- GET `/users/<user_uuid>` — Perfil público
- GET `/users/search` — Buscar usuarios

- GET `/friends` — Listar amistades y solicitudes
- POST `/friends/request` — Solicitar amistad
- POST `/friends/accept` — Aceptar solicitud
- POST `/friends/reject` — Rechazar
- POST `/friends/unfriend` — Eliminar/

- POST `/posts/<id>/like` — Dar like
- DELETE `/posts/<id>/like` — Quitar like
- GET `/posts/<id>/comments` — Listar comentarios
- POST `/posts/<id>/comments` — Comentar
- DELETE `/posts/<id>/comments/<cid>` — Borrar comentario
- POST `/posts/<id>/share` — Compartir post con amigo

- GET `/me/interactions` — Eventos de interacciones propias (likes, comments, shares)

> Para llamadas autenticadas incluya header: `Authorization: Bearer <access_token>`

---

## Ejemplo rápido (curl)

1. Registrar:

```bash
curl -X POST http://127.0.0.1:5000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"nombre":"Juan","apellido":"Perez","email":"juan@example.com","fecha_nacimiento":"1998-01-01","username":"juan","password":"Abc12345"}'
```

2. Login:

```bash
curl -X POST http://127.0.0.1:5000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"juan@example.com","password":"Abc12345"}'
```

3. Obtener perfil (con token):

```bash
curl -H "Authorization: Bearer <TOKEN>" http://127.0.0.1:5000/users/me
```

---

## ✅ Lo que aprendí y habilidades demostradas

Este proyecto demuestra competencias en:

- Diseño y construcción de APIs REST seguras y bien estructuradas
- Autenticación con JWT y gestión segura de contraseñas
- Modelado relacional con SQLAlchemy y migraciones con Alembic
- Manejo de archivos (uploads) y validaciones de seguridad
- Buenas prácticas en manejo de errores y respuestas JSON consistentes

Es ideal para mostrar en tu portafolio y enlazar en tu perfil de GitHub como evidencia del aprendizaje en el Politécnico de la Suramericana.

---

## 📌 Contribuciones y próximos pasos

- Frontend separado (sitio/SPA) que consume esta API — existe en otra carpeta del proyecto
- Mejoras sugeridas: pruebas unitarias/integración automáticas, cobertura, CI, y documentación OpenAPI/Swagger

---

## 👨‍💻 Autor

**Estudiante**: [DanielLenoz]  
**Universidad**: Polisura  
**Programa**: Desarrollo Web

---

## Licencia

Este proyecto se encuentra bajo la Licencia [MIT](LICENSE).

---

<div align="center">
  
  <p><em>Desarrollado con ❤️ para Polisura</em></p>
</div>
