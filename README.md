# WebApp - Aplicación Web modular en Django

Este es un proyecto web modular desarrollado en **Django 6** que integra una serie de aplicaciones y funcionalidades comunes para un sitio web corporativo o de comercio electrónico. La aplicación está estructurada de forma modular mediante aplicaciones independientes de Django (`apps`) para facilitar el mantenimiento y la escalabilidad.

---

## 🚀 Características Principales

El proyecto se compone de las siguientes aplicaciones internas:

*   **`proyectoWebApp` (Core):** Gestiona la página de inicio (`Home`) y define la plantilla base HTML (`base.html`) que unifica el diseño (estilos, barra de navegación, pie de página, etc.).
*   **`servicios`:** Administra y muestra un catálogo de los servicios ofrecidos. Cada servicio cuenta con un título, descripción e imagen.
*   **`blog`:** Sistema de blog estructurado por categorías. Permite crear artículos (`Posts`) vinculados a un autor y a múltiples categorías, con filtrado dinámico.
*   **`contacto`:** Formulario de contacto que realiza validaciones y envía correos electrónicos mediante SMTP (ej. Gmail).
*   **`tienda`:** Catálogo de productos organizado por categorías, que muestra precio, imagen y disponibilidad.
*   **`carro`:** Implementación de un carrito de compras basado en **sesiones de Django**. Permite agregar, restar, eliminar productos y limpiar el carrito de forma dinámica.

---

## 🛠️ Requisitos Previos

Asegúrate de tener instalado:
*   [Python 3.10+](https://www.python.org/)
*   Gestor de paquetes `pip`

---

## 🔧 Instalación y Configuración

Sigue estos pasos para poner en marcha el proyecto localmente:

### 1. Descargar o clonar el proyecto y acceder al directorio
```bash
cd webApp
```

### 2. Crear y activar el entorno virtual
En Windows:
```powershell
python -m venv env
.\env\Scripts\activate
```

En macOS/Linux:
```bash
python3 -m venv env
source env/bin/activate
```

### 3. Instalar las dependencias
Instala los paquetes necesarios definidos en `requirements.txt`:
```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno
Crea un archivo `.env` en la raíz del proyecto (basado en el archivo `.env.example` que puedes crear a continuación).

Ejemplo de contenido para tu `.env`:
```env
DEBUG=True
SECRET_KEY='tu-clave-secreta-django'
EMAIL_HOST_USER='tu-correo@gmail.com'
EMAIL_HOST_PASSWORD='tu-contraseña-de-aplicacion'
```

> ⚠️ **Importante**: Nunca subas el archivo `.env` a sistemas de control de versiones como Git. Ya está incluido en tu archivo `.gitignore`.

### 5. Aplicar migraciones
Crea y aplica el esquema de base de datos SQLite:
```bash
python manage.py migrate
```

### 6. Crear un Superusuario
Crea una cuenta administrativa para acceder al panel de administración de Django (`/admin`):
```bash
python manage.py createsuperuser
```

### 7. Ejecutar el servidor de desarrollo
Inicia el servidor local:
```bash
python manage.py runserver
```
Accede a la aplicación en tu navegador en: [http://127.0.0.1:8000/](http://127.0.0.1:8000/)

---

## 📁 Estructura del Proyecto

```text
webApp/
│
├── webApp/                  # Configuración principal del proyecto Django
│   ├── settings.py          # Configuración global de la aplicación
│   └── urls.py              # Enrutador principal de URLs
│
├── proyectoWebApp/          # Aplicación núcleo del sitio (Home y Base templates)
├── servicios/               # Aplicación para el catálogo de servicios
├── blog/                    # Aplicación para el sistema de artículos y blog
├── contacto/                # Aplicación para el formulario de contacto y envío de emails
├── tienda/                  # Aplicación para el catálogo de productos
├── carro/                   # Aplicación para el carrito de compras (Sesiones)
│
├── media/                   # Archivos subidos por los usuarios (Imágenes de productos/servicios)
├── db.sqlite3               # Base de datos local para desarrollo
├── .env.example             # Plantilla de variables de entorno
├── requirements.txt         # Dependencias de Python
└── manage.py                # Utilidad de Django para comandos
```

---

## 📝 Detalles de Implementación Destacados

### Configuración de Email SMTP (`contacto`)
La aplicación usa la biblioteca `django.core.mail.backends.smtp.EmailBackend` para el envío de correos. Para usar tu cuenta Gmail, asegúrate de activar la autenticación de dos pasos y generar una **"Contraseña de aplicación"** en tu panel de seguridad de Google, la cual colocarás en el valor `EMAIL_HOST_PASSWORD` de tu `.env`.

### Carrito de Compras (`carro`)
El carrito está desacoplado mediante una clase `Carro` en `carro/carro.py` que lee y escribe de la sesión del usuario (`request.session`).

Para mostrar el importe total del carrito de forma global en todas las plantillas (como se usa en `tienda.html`), se define un procesador de contexto personalizado en `carro/context_processors.py`.

> 💡 **Nota de Configuración**:
> Recuerda añadir el procesador de contexto `'carro.context_processors.importe_total'` a la lista de `context_processors` dentro de `TEMPLATES` en tu archivo `webApp/settings.py` para que la variable `{{importe_total}}` funcione correctamente en todo el sitio:
> ```python
> 'context_processors': [
>     ...
>     'carro.context_processors.importe_total',
> ],
> ```
