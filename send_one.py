#!/usr/bin/env python3
"""Script que corre en GitHub Actions para enviar UN CV."""
import os
import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.email_sender import enviar_cv

job_id      = os.environ.get("JOB_ID", "")
email_body  = os.environ.get("EMAIL_BODY", "")
cv_folder   = os.environ.get("CV_FOLDER", "")
titulo      = os.environ.get("JOB_TITULO", "Pasantía")
empresa     = os.environ.get("JOB_EMPRESA", "Empresa")
email_dest  = os.environ.get("EMAIL_DESTINO", "")

# Intentar obtener email de destino del jobs.json si no viene por env
if not email_dest:
    jobs_file = Path("data/jobs.json")
    if jobs_file.exists():
        jobs = json.loads(jobs_file.read_text(encoding="utf-8"))
        job = jobs.get(job_id, {})
        email_dest = job.get("email_contacto", "")

if not email_dest:
    print("⚠ No hay email de destino. No se puede enviar.")
    print("El dashboard mostrará la oferta para aplicación manual.")
    sys.exit(0)

asunto = f"Postulación: {titulo} — Lucas Gabriel Sosa"
ok = enviar_cv(
    destinatario=email_dest,
    asunto=asunto,
    cuerpo=email_body,
    cv_carpeta=cv_folder,
)

if ok:
    print(f"✅ Email enviado a {email_dest}")
else:
    print(f"❌ Error al enviar email")
    sys.exit(1)
