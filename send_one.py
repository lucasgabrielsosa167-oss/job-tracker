#!/usr/bin/env python3
"""Envía un CV: por email si hay dirección, o completando el formulario de la plataforma."""
import os
import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.email_sender import enviar_cv

job_id     = os.environ.get("JOB_ID", "")
email_body = os.environ.get("EMAIL_BODY", "")
cv_folder  = os.environ.get("CV_FOLDER", "")
titulo     = os.environ.get("JOB_TITULO", "Pasantía")
empresa    = os.environ.get("JOB_EMPRESA", "Empresa")
email_dest = os.environ.get("EMAIL_DESTINO", "")

# Leer datos del job desde jobs.json
job = {}
jobs_file = Path("data/jobs.json")
if jobs_file.exists():
    jobs = json.loads(jobs_file.read_text(encoding="utf-8"))
    job = jobs.get(job_id, {})
    if not email_dest:
        email_dest = job.get("email_contacto", "")

plataforma = job.get("plataforma", "")
job_url    = job.get("url", "")

# ── Ruta A: hay email de destino ────────────────────────────────────────────
if email_dest:
    asunto = f"Postulación: {titulo} — Lucas Gabriel Sosa"
    ok = enviar_cv(
        destinatario=email_dest,
        asunto=asunto,
        cuerpo=email_body,
        cv_carpeta=cv_folder,
    )
    if ok:
        print(f"✅ Email enviado a {email_dest}")
        sys.exit(0)
    else:
        print("❌ Error al enviar email")
        sys.exit(1)

# ── Ruta B: sin email → completar formulario en la plataforma ───────────────
print(f"Sin email de destino. Completando formulario en {plataforma}...")

if not job_url:
    print("❌ Sin URL del puesto — no se puede postular automáticamente")
    sys.exit(1)

from src.form_filler import postular
ok = postular(plataforma, job_url, email_body)

if ok:
    print(f"✅ Formulario completado en {plataforma}")
    sys.exit(0)
else:
    print(f"❌ No se pudo completar el formulario en {plataforma}")
    sys.exit(1)
