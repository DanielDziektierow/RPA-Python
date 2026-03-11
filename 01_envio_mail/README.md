# 📧 Mini-Proyecto 01 — Envío de Mail con Python

Automatización del envío de correos electrónicos usando Python.

## Descripción

Este proyecto demuestra cómo enviar emails de forma automática utilizando la librería `smtplib` de Python junto con `email.mime` para construir mensajes con formato HTML.

El script corre en un **bucle interactivo**: pedís el destinatario por consola, enviás el mail, y podés repetir el proceso con otro destinatario sin reiniciar el script.

## Estructura

```
01_envio_mail/
│
├── main.py                  # Script principal de envío (interactivo, con bucle)
├── config.py                # Configuración del servidor y credenciales (cargado desde .env)
├── templates/
│   └── template.html        # Plantilla HTML del correo
├── .env.example             # Ejemplo de variables de entorno (sin datos reales)
├── EXPLICACION_TRAINEE.md   # Explicación detallada del código para principiantes
└── README.md
```

## Requisitos

- Python 3.8+
- Librería `python-dotenv`

Instalar dependencias:

```bash
pip install python-dotenv
```

## Configuración

1. Copiar el archivo `.env.example` a `.env`:
   ```bash
   cp .env.example .env
   ```
2. Completar el `.env` con tus credenciales reales.

## Uso

```bash
python main.py
```

Al ejecutarlo, el script pedirá el email del destinatario por consola y, luego de enviarlo, preguntará si deseás enviar otro:

```
📬 Ingresá el email del destinatario: alguien@ejemplo.com
✅ Correo enviado exitosamente a alguien@ejemplo.com
¿Querés enviar otro mail? (s/n):
```

## Variables de entorno necesarias

| Variable         | Descripción                             |
| ---------------- | --------------------------------------- |
| `EMAIL_SENDER`   | Dirección de correo del remitente       |
| `EMAIL_PASSWORD` | Contraseña o App Password del remitente |
| `SMTP_HOST`      | Servidor SMTP (ej: `smtp.gmail.com`)    |
| `SMTP_PORT`      | Puerto SMTP (ej: `587`)                 |

> ⚠️ **Nunca subas tu archivo `.env` al repositorio.** Está incluido en el `.gitignore` raíz.

> 💡 El destinatario se ingresa de forma interactiva al correr el script, no hace falta definirlo en el `.env`.

## Notas por proveedor de mail

| Proveedor       | SMTP_HOST               | SMTP_PORT |
| --------------- | ----------------------- | --------- |
| Hotmail/Outlook | `smtp-mail.outlook.com` | `587`     |
| Gmail           | `smtp.gmail.com`        | `587`     |
| Yahoo           | `smtp.mail.yahoo.com`   | `587`     |

**Gmail**: requiere generar una **App Password** en lugar de usar la contraseña habitual:
[Configurar App Passwords en Google](https://myaccount.google.com/apppasswords)
