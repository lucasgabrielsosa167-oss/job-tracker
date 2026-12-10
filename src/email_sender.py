"""Envío de emails con CV adjunto via Gmail SMTP + App Password."""
import base64
import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from pathlib import Path

CV_BASE = Path(__file__).parent.parent / "cvs"
REMITENTE = "lucasgabrielsosa167@gmail.com"


def _app_password() -> str:
    pw = os.environ.get("GMAIL_APP_PASSWORD", "")
    if not pw:
        raise RuntimeError("Falta GMAIL_APP_PASSWORD en las variables de entorno")
    return pw


def enviar_cv(
    destinatario: str,
    asunto: str,
    cuerpo: str,
    cv_carpeta: str,
) -> bool:
    cv_path = CV_BASE / cv_carpeta / "CV_Lucas_Sosa.pdf"
    if not cv_path.exists():
        print(f"CV no encontrado: {cv_path}")
        return False

    msg = MIMEMultipart()
    msg["From"] = REMITENTE
    msg["To"] = destinatario
    msg["Subject"] = asunto
    msg.attach(MIMEText(cuerpo, "plain", "utf-8"))

    with open(cv_path, "rb") as f:
        part = MIMEBase("application", "octet-stream")
        part.set_payload(f.read())
        encoders.encode_base64(part)
        part.add_header("Content-Disposition", "attachment; filename=CV_Lucas_Sosa.pdf")
        msg.attach(part)

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(REMITENTE, _app_password())
            server.sendmail(REMITENTE, destinatario, msg.as_string())
        print(f"Email enviado a {destinatario}")
        return True
    except Exception as e:
        print(f"Error enviando email: {e}")
        return False
