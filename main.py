#!/usr/bin/env python3
"""
Job Tracker — Lucas Gabriel Sosa
Busca ofertas en todas las plataformas, filtra, hace análisis ATS
y actualiza el dashboard HTML.
"""
import json
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.config import KEYWORDS_BUSQUEDA, RADIO_KM, PLATAFORMAS
from src.geo_filter import esta_dentro_del_radio, distancia_km
from src.cv_matcher import analisis_reclutador

DATA_DIR = Path(__file__).parent / "data"
JOBS_FILE = DATA_DIR / "jobs.json"
DOCS_DIR = Path(__file__).parent / "docs"


def cargar_jobs() -> dict:
    if JOBS_FILE.exists():
        return json.loads(JOBS_FILE.read_text(encoding="utf-8"))
    return {}


def guardar_jobs(jobs: dict):
    DATA_DIR.mkdir(exist_ok=True)
    JOBS_FILE.write_text(json.dumps(jobs, ensure_ascii=False, indent=2), encoding="utf-8")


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
        elif plat == "bumeran":
            from src.scrapers.bumeran import obtener_descripcion
            return obtener_descripcion(url)
        elif plat == "zonajobs":
            from src.scrapers.zonajobs import obtener_descripcion
            return obtener_descripcion(url)
    except Exception:
        pass
    return ""


def run():
    print(f"\n{'='*60}")
    print(f"JOB TRACKER — {datetime.now().strftime('%d/%m/%Y %H:%M')}")
    print(f"{'='*60}\n")

    jobs = cargar_jobs()
    nuevas = []

    # 1. Scraping de portales
    todas = []
    for plat in PLATAFORMAS:
        resultados = scrape_plataforma(plat)
        print(f"    {len(resultados)} ofertas encontradas en {plat}")
        todas.extend(resultados)
        time.sleep(2)

    # 2. Scraping de posts de LinkedIn (RRHH)
    try:
        from src.scrapers.linkedin_posts import buscar_posts
        posts = buscar_posts()
        print(f"    {len(posts)} posts de RRHH encontrados")
        todas.extend(posts)
    except Exception as e:
        print(f"    Posts LinkedIn: {e}")

    print(f"\nTotal bruto: {len(todas)} ofertas\n")

    # 3. Filtrar y analizar
    for oferta in todas:
        job_id = oferta["id"]
        if job_id in jobs:
            continue

        # Filtro geográfico
        km = distancia_km(oferta.get("lugar", ""))
        if km > RADIO_KM:
            print(f"  [LEJOS {km:.0f}km] {oferta['titulo']}")
            continue

        # Obtener descripción
        desc = obtener_descripcion(oferta)
        oferta["descripcion"] = desc
        time.sleep(1)

        # Análisis
        analisis = analisis_reclutador(
            oferta["titulo"],
            oferta["empresa"],
            desc,
        )

        if not analisis["califica"]:
            print(f"  [NO CALIFICA] {oferta['titulo']} — {analisis['razon']}")
            continue

        # Email: del análisis o del campo del scraper
        email = analisis.pop("email_contacto", "") or oferta.get("email_contacto", "")

        oferta["analisis"] = analisis
        oferta["estado"] = "nuevo"
        oferta["fecha_encontrada"] = datetime.now().isoformat()
        oferta["distancia_km"] = round(km, 1)
        oferta["area"] = analisis.get("area", "General")
        oferta["email_contacto"] = email
        oferta["asunto_sugerido"] = analisis.get("asunto_sugerido", "")
        oferta["mensaje_sugerido"] = analisis.get("mensaje_sugerido", "")

        jobs[job_id] = oferta
        nuevas.append(oferta)
        print(f"  [✓] {oferta['titulo']} @ {oferta['empresa']} | {km:.0f}km | ATS {analisis['score']}%")

    guardar_jobs(jobs)
    print(f"\n{len(nuevas)} ofertas nuevas encontradas.")

    # 4. Generar dashboard
    from src.html_generator import generar_dashboard
    generar_dashboard(jobs)
    print("Dashboard actualizado.")

    return nuevas


if __name__ == "__main__":
    run()
    sys.exit(0)
