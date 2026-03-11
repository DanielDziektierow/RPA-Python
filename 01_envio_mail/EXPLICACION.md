# 📧 Explicación del Proyecto — Envío de Mail con Python
> Para desarrolladores trainees 🐣

---

## ¿Qué hace este proyecto?

Este script automatiza el envío de un correo electrónico usando Python puro.
No hace falta ninguna API externa ni servicio de terceros (como SendGrid).
Solo necesitás una cuenta de mail y Python.

---

## 🗂️ Estructura de archivos y para qué sirve cada uno

```
01_envio_mail/
│
├── main.py              ← El script que corre todo
├── config.py            ← Lee las credenciales del archivo .env
├── .env                 ← Tus datos reales (¡nunca lo subas al repo!)
├── .env.example         ← Plantilla vacía del .env para compartir
├── templates/
│   └── template.html    ← El diseño del correo en HTML
└── EXPLICACION_TRAINEE.md (este archivo)
```

---

## 📄 Archivo por archivo

### `.env` (lo creás vos, copiando `.env.example`)

```
EMAIL_SENDER=dz09dz@hotmail.com
EMAIL_PASSWORD=tu_contraseña_o_app_password
EMAIL_RECEIVER=destinatario@ejemplo.com
SMTP_HOST=smtp-mail.outlook.com
SMTP_PORT=587
```

Este archivo guarda información **sensible** (contraseñas, emails).
Por eso **jamás se sube al repositorio**. El `.gitignore` lo excluye automáticamente.

> 💡 Las variables de entorno son una convención muy usada para separar
> la configuración del código. Así el mismo script funciona para
> cualquier cuenta sin tocar el código.

---

### `config.py` — Lector de configuración

```python
import os
from dotenv import load_dotenv

load_dotenv()  # Lee el archivo .env y lo carga en memoria

EMAIL_SENDER   = os.getenv("EMAIL_SENDER")   # Busca la variable EMAIL_SENDER en el .env
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
EMAIL_RECEIVER = os.getenv("EMAIL_RECEIVER")
SMTP_HOST      = os.getenv("SMTP_HOST", "smtp.gmail.com")  # Si no existe en .env, usa este valor por defecto
SMTP_PORT      = int(os.getenv("SMTP_PORT", 587))           # Lo convierte a número entero
```

**¿Qué hace `os.getenv("NOMBRE")`?**
Busca una variable de entorno llamada exactamente `NOMBRE`.
La clave que le pasás es el **nombre de la variable**, NO el valor.
Por ejemplo: `os.getenv("EMAIL_SENDER")` busca la variable `EMAIL_SENDER` en el `.env`
y devuelve su valor (`dz09dz@hotmail.com`).

> ⚠️ Error común de principiante: escribir el valor (el mail) en lugar del nombre
> de la variable como clave. Siempre va el nombre.

---

### `templates/template.html` — El cuerpo del correo

Es simplemente un archivo HTML como cualquier página web.
Lo usamos para que el correo tenga formato, colores y estructura visual.

El script lo lee como texto y lo adjunta al mensaje como contenido HTML.

---

### `main.py` — El script principal

```python
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

from config import EMAIL_SENDER, EMAIL_PASSWORD, EMAIL_RECEIVER, SMTP_HOST, SMTP_PORT
```

**¿Qué es `smtplib`?**
Es una librería que viene incluida en Python (no hay que instalarla).
Permite conectarse a un servidor de correo usando el protocolo **SMTP**,
que es el estándar para enviar emails.

**¿Qué es MIME?**
MIME es el formato estándar de los emails modernos.
`MIMEMultipart` crea un "contenedor" para el mensaje.
`MIMEText` agrega el cuerpo del mensaje (en este caso, el HTML).

---

```python
def load_template(path: str) -> str:
    return Path(path).read_text(encoding="utf-8")
```

Esta función simplemente lee el archivo HTML y lo devuelve como texto.
`Path` es una forma moderna y multiplataforma de trabajar con rutas de archivos.

---

```python
def send_email(subject: str, html_body: str) -> None:
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = EMAIL_SENDER
    msg["To"] = EMAIL_RECEIVER
    msg.attach(MIMEText(html_body, "html", "utf-8"))

    with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
        server.ehlo()       # Se presenta al servidor ("hola, soy un cliente SMTP")
        server.starttls()   # Activa el cifrado TLS (seguridad en la conexión)
        server.login(EMAIL_SENDER, EMAIL_PASSWORD)  # Se autentica
        server.sendmail(EMAIL_SENDER, EMAIL_RECEIVER, msg.as_string())  # Envía
```

**Paso a paso del envío:**
1. Se crea el objeto mensaje con el asunto, remitente y destinatario.
2. Se adjunta el HTML como cuerpo del correo.
3. Se abre una conexión con el servidor SMTP del proveedor de mail.
4. `starttls()` activa el cifrado para que la contraseña viaje segura.
5. Se hace login y se envía el mensaje.
6. El bloque `with` cierra la conexión automáticamente al terminar.

---

```python
if __name__ == "__main__":
    ...
```

Esta condición significa: **"solo corré este código si ejecutás este archivo directamente"**.
Sirve para que si otro script importa `main.py`, no se dispare el envío automáticamente.
Es una buena práctica siempre usarla.

---

## 🚀 Cómo usar el proyecto paso a paso

### 1. Instalar la dependencia

```bash
pip install python-dotenv
```

> `python-dotenv` es la única librería externa. El resto (`smtplib`, `email`, `pathlib`)
> ya vienen incluidas en Python.

### 2. Crear tu archivo `.env`

Copiá el archivo `.env.example` y renombralo a `.env`:

```bash
# En Windows (PowerShell)
copy .env.example .env
```

Luego abrí el `.env` y completá con tus datos reales:

```
EMAIL_SENDER=dz09dz@hotmail.com
EMAIL_PASSWORD=tu_contraseña
EMAIL_RECEIVER=quien_recibe@ejemplo.com
SMTP_HOST=smtp-mail.outlook.com
SMTP_PORT=587
```

### 3. Configurar el servidor SMTP según tu proveedor

| Proveedor           | SMTP_HOST               | SMTP_PORT |
| ------------------- | ----------------------- | --------- |
| **Hotmail/Outlook** | `smtp-mail.outlook.com` | `587`     |
| Gmail               | `smtp.gmail.com`        | `587`     |
| Yahoo               | `smtp.mail.yahoo.com`   | `587`     |

> ⚠️ **Importante para Hotmail/Outlook**: usá tu contraseña normal.
> Para Gmail necesitás crear una "App Password" desde la configuración de tu cuenta Google.

### 4. Ejecutar el script

```bash
cd 01_envio_mail
python main.py
```

Si todo está bien, verás en la consola:
```
✅ Correo enviado exitosamente a destinatario@ejemplo.com
```

---

## ❓ Errores comunes y soluciones

| Error                         | Causa probable                      | Solución                                      |
| ----------------------------- | ----------------------------------- | --------------------------------------------- |
| `SMTPAuthenticationError`     | Contraseña incorrecta o bloqueada   | Verificar credenciales o usar App Password    |
| `ConnectionRefusedError`      | Host/puerto incorrecto              | Verificar `SMTP_HOST` y `SMTP_PORT` en `.env` |
| `ModuleNotFoundError: dotenv` | No instalaste la librería           | Correr `pip install python-dotenv`            |
| `NoneType` en sender/receiver | El `.env` no existe o tiene errores | Verificar que el `.env` está bien creado      |

---

## 🧠 Conceptos clave que aprendiste con este proyecto

- **Variables de entorno**: separar configuración sensible del código.
- **SMTP**: protocolo estándar para enviar emails.
- **MIME**: formato estándar de los mensajes de correo.
- **TLS**: cifrado de la conexión para transmitir datos de forma segura.
- **`if __name__ == "__main__"`**: buena práctica para organizar scripts en Python.
- **Módulos de la librería estándar**: usar herramientas que vienen con Python sin instalar nada extra.
