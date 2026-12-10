"""Envío de emails con CV adjunto via Gmail API."""
import base64
import json
import os
import sys
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from pathlib import Path

CV_BASE = Path(__file__).parent.parent / "cvs"


def _get_service():
    """Autentica con Gmail API."""
    try:
        from google.oauth2.credentials import Credentials
        from google.auth.transport.requests import Request
        from googleapiclient.discovery import build
        import pickle

        SCOPES = ["https://www.googleapis.com/auth/gmail.send"]
        creds = None
        token_path = Path(__file__).parent.parent / "data" / "token.pickle"
        creds_path = Path(__file__).parent.parent / "data" / "credentials.json"

        if token_path.exists():
            with open(token_path, "rb") as f:
                creds = pickle.load(f)

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                from google_auth_oauthlib.flow import InstalledAppFlow
                flow = InstalledAppFlow.from_client_secrets_file(str(creds_path), SCOPES)
                creds = flow.run_local_server(port=0)
            with open(token_path, "wb") as f:
                import pickle
                pickle.dump(creds, f)

        return build("gmail", "v1", credentials=creds)
    except Exception as e:
        print(f"Error autenticando Gmail: {e}")
        return None


def enviar_cv(
    destinatario: str,
    asunto: str,
    cuerpo: str,
    cv_carpeta: str,
    referencia: str = "",
) -> bool:
    """
    Envía un email con el CV adjunto.
    cv_carpeta: nombre de la subcarpeta en cvs/
    """
    try:
        cv_path = CV_BASE / cv_carpeta / "CV_Lucas_Sosa.pdf"
        if not cv_path.exists():
            print(f"CV no encontrado: {cv_path}")
            return False

        msg = MIMEMultipart()
        msg["From"] = "lucasgabrielsosa167@gmail.com"
        msg["To"] = destinatario
        msg["Subject"] = asunto

        msg.attach(MIMEText(cuerpo, "plain", "utf-8"))

        with open(cv_path, "rb") as f:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(f.read())
            encoders.encode_base64(part)
            part.add_header(
                "Content-Disposition",
                f"attachment; filename=CV_Lucas_Sosa.pdf",
            )
            msg.attach(part)

        service = _get_service()
        if not service:
            return False

        raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
        service.users().messages().send(userId="me", body={"raw": raw}).execute()
        print(f"Email enviado a {destinatario}")
        return True

    except Exception as e:
        print(f"Error enviando email: {e}")
        return False


def enviar_desde_github_actions(job_data: dict) -> bool:
    """Versión para GitHub Actions usando variable de entorno GMAIL_TOKEN."""
    token_b64 = os.environ.get("GMAIL_TOKEN")
    if not token_b64:
        print("GMAIL_TOKEN no configurado")
        return False
    # Decodificar token y usarlo
    token_bytes = base64.b64decode(token_b64)
    token_path = Path("/tmp/token.pickle")
    token_path.write_bytes(token_bytes)
    # Ahora usar el servicio
    return enviar_cv(
        destinatario=job_data["email_contacto"],
        asunto=job_data["asunto_email"],
        cuerpo=job_data["intro_email"],
        cv_carpeta=job_data["cv"],
    )
