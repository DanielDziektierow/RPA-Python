# 🌐 Mini-Proyecto 02 — Login Web con Selenium

Automatización del inicio de sesión en una página web usando Python y Selenium.

## Descripción

Este script abre un navegador de forma automática, navega a una URL de login, completa el usuario y contraseña, y verifica si el acceso fue exitoso.

## Estructura

```
02_login_web/
│
├── main.py          # Script principal con Selenium
├── config.py        # Credenciales cargadas desde .env
├── .env.example     # Plantilla de variables de entorno
└── README.md
```

## Requisitos

- Python 3.8+
- Google Chrome instalado
- Librerías: `selenium`, `webdriver-manager`, `python-dotenv`

Instalar dependencias:

```bash
pip install selenium webdriver-manager python-dotenv
```

## Configuración

1. Copiar `.env.example` a `.env`:
   ```bash
   cp .env.example .env
   ```
2. Completar el `.env` con tus credenciales.

## Uso

```bash
python main.py
```

El script abrirá Chrome automáticamente, completará el formulario de login y reportará en consola si el acceso fue exitoso o no.

## Variables de entorno

| Variable    | Descripción                          |
|-------------|--------------------------------------|
| `LOGIN_URL` | URL del formulario de login          |
| `USERNAME`  | Usuario para el login                |
| `PASSWORD`  | Contraseña para el login             |

> ⚠️ **Nunca subas tu archivo `.env` al repositorio.** Está incluido en el `.gitignore` raíz.
