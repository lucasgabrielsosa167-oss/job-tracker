#!/usr/bin/env python3
"""
Job Tracker — Lucas Gabriel Sosa
Busca ofertas en todas las plataformas, filtra, hace matching de CV
y actualiza el dashboard HTML.
"""
import json
import os
import sys
import time
import hashlib
from datetime import datetime
from pathlib import Path

# Agregar src al path
sys.path.insert(0, str(Path(__file__).parent))

from src.config import KEYWORDS_BUSQUEDA, RADIO_KM, PLATAFORMAS
from src.geo_filter import esta_dentro_del_radio
from src.cv_matcher import analisis_reclutador

DATA_DIR = Path(__file__).parent / "data"
JOBS_FILE = DATA_DIR / "jobs.json"
APPS_FILE = DATA_DIR / "applications.json"
DOCS_DIR = Path(__file__).parent / "docs"


def cargar_jobs() -> dict:
    if JOBS_FILE.exists():
        return json.loads(JOBS_FILE.read_text(encoding="utf-8"))
    return {}


def guardar_jobs(jobs: dict):
    DATA_DIR.mkdir(exist_ok=True)
    JOBS_FILE.write_text(json.dumps(jobs, ensure_ascii=False, indent=2), encoding="utf-8")


def cargar_apps() -> dict:
    if APPS_FILE.exists():
        return json.loads(APPS_FILE.read_text(encoding="utf-8"))
    return {}


def guardar_apps(apps: dict):
    DATA_DIR.mkdir(exist_ok=True)
    APPS_FILE.write_text(json.dumps(apps, ensure_ascii=False, indent=2), encoding="utf-8")


def scrape_plataforma(nombre: str) -> list[dict]:
    print(f"  → Buscando en {nombre}...")
    try:
        if nombre == "linkedin":
            from src.scrapers.linkedin import buscar
        elif nombre == "computrabajo":
            from src.scrapers.computrabajo import buscar
        elif nombre == "bumeran":
            from src.scrapers.bumeran import buscar
        elif nombre == "zonajobs":
            from src.scrapers.zonajobs import buscar
        elif nombre == "indeed":
            from src.scrapers.indeed import buscar
        else:
            return []
        return buscar(KEYWORDS_BUSQUEDA)
    except Exception as e:
        print(f"    Error en {nombre}: {e}")
        return []


def obtener_descripcion(oferta: dict) -> str:
    """Intenta obtener la descripción completa de la oferta."""
    try:
        plat = oferta.get("plataforma", "").lower()
        url = oferta.get("url", "")
        if not url:
            return ""
        if plat == "linkedin":
            from src.scrapers.linkedin import obtener_descripcion
            return obtener_descripcion(url)
        elif plat == "computrabajo":
            from src.scrapers.computrabajo import obtener_descripcion
            return obtener_descripcion(url)
    except Exception:
        pass
    return ""


def run():
    print(f"\n{'='*60}")
    print(f"JOB TRACKER — {datetime.now().strftime('%d/%m/%Y %H:%M')}")
    print(f"{'='*60}\n")

    jobs = cargar_jobs()
    apps = cargar_apps()
    nuevas = []

    # 1. Scraping
    todas = []
    for plat in PLATAFORMAS:
        resultados = scrape_plataforma(plat)
        print(f"    {len(resultados)} ofertas encontradas en {plat}")
        todas.extend(resultados)
        time.sleep(2)

    print(f"\nTotal bruto: {len(todas)} ofertas\n")

    # 2. Filtrar y analizar
    for oferta in todas:
        job_id = oferta["id"]
        if job_id in jobs:
            continue  # ya conocida

        # Filtro geográfico
        if not esta_dentro_del_radio(oferta.get("lugar", ""), RADIO_KM):
            print(f"  [LEJOS] {oferta['titulo']} — {oferta['lugar']}")
            continue

        # Obtener descripción
        desc = obtener_descripcion(oferta)
        oferta["descripcion"] = desc
        time.sleep(1)

        # Análisis como reclutador
        analisis = analisis_reclutador(
            oferta["titulo"],
            oferta["empresa"],
            desc,
        )

        if not analisis["califica"]:
            print(f"  [NO CALIFICA] {oferta['titulo']} — {analisis['razon']}")
            continue

        oferta["analisis"] = analisis
        oferta["estado"] = "nuevo"
        oferta["fecha_encontrada"] = datetime.now().isoformat()

        jobs[job_id] = oferta
        nuevas.append(oferta)
        print(f"  [✓ NUEVO] {oferta['titulo']} @ {oferta['empresa']} (score {analisis['score']})")

    guardar_jobs(jobs)
    print(f"\n{len(nuevas)} ofertas nuevas encontradas.")

    # 3. Generar HTML
    from src.html_generator import generar_dashboard
    generar_dashboard(jobs, apps)
    print("Dashboard HTML actualizado.")

    return nuevas


if __name__ == "__main__":
    nuevas = run()
    sys.exit(0)
