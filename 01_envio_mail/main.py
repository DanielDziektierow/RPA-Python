import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

from config import EMAIL_SENDER, EMAIL_PASSWORD, SMTP_HOST, SMTP_PORT


def load_template(path: str) -> str:
    """Carga el contenido de la plantilla HTML."""
    return Path(path).read_text(encoding="utf-8")


def send_email(subject: str, html_body: str, receiver: str) -> None:
    """Envía un correo electrónico con cuerpo HTML."""

    # Construir el mensaje
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = EMAIL_SENDER
    msg["To"] = receiver

    # Adjuntar el cuerpo HTML
    msg.attach(MIMEText(html_body, "html", "utf-8"))

    # Conectar al servidor SMTP y enviar
    with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
        server.ehlo()
        server.starttls()          # Iniciar cifrado TLS
        server.login(EMAIL_SENDER, EMAIL_PASSWORD)
        server.sendmail(EMAIL_SENDER, receiver, msg.as_string())

    print(f"✅ Correo enviado exitosamente a {receiver}")

#============================================================================
 #                           MAIN
#============================================================================
if __name__ == "__main__":
    template_path = Path(__file__).parent / "templates" / "template.html"  # Guardo los datos del template de mail.
    html_content = load_template(template_path)  # Extraemos el contenido del HTML.

    while True:
        # Pedimos el destinatario por consola
        email_receiver = input("\n📬 Ingresá el email del destinatario: ").strip()

        # Validación básica: verificamos que tenga @ y al menos un punto después
        if "@" not in email_receiver or "." not in email_receiver.split("@")[-1]:
            print("❌ El email ingresado no parece válido. Intentá de nuevo.")
            continue  # Vuelve al inicio del bucle sin enviar

        # Enviamos el mail.
        send_email(
            subject="🤖 Prueba de envío automático - RPA Python",
            html_body=html_content,
            receiver=email_receiver,
        )

        # Preguntamos si quiere enviar otro
        otra = input("¿Querés enviar otro mail? (s/n): ").strip().lower()
        if otra != "s":
            print("👋 ¡Hasta luego!")
            break
