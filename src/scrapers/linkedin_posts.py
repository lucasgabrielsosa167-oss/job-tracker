"""
Scraper de posts de RRHH en LinkedIn vía búsqueda en Google.
Busca publicaciones de agentes de RRHH que ofrezcan pasantías,
sin necesidad de login en LinkedIn.
"""
import requests
from bs4 import BeautifulSoup
import time
import random
import re
from datetime import datetime

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "es-AR,es;q=0.9",
    "Accept": "text/html,application/xhtml+xml",
}

# Búsquedas en Google para encontrar posts de RRHH en LinkedIn
GOOGLE_QUERIES = [
    'site:linkedin.com/posts "pasantía" "ingeniería industrial" "Buenos Aires"',
    'site:linkedin.com/posts "pasante" "ingeniero industrial" "Argentina"',
    'site:linkedin.com/posts "buscamos pasante" "industrial"',
    'site:linkedin.com "pasantía" "RRHH" "ingeniero industrial" -jobs',
]

EMAIL_RE = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b')


def _buscar_google(query: str) -> list[dict]:
    """Busca en Google y extrae resultados."""
    resultados = []
    try:
        url = "https://www.google.com/search"
        params = {"q": query, "num": "10", "hl": "es", "gl": "ar", "tbs": "qdr:w"}
        resp = requests.get(url, headers=HEADERS, params=params, timeout=15)
        if resp.status_code != 200:
            return []

        soup = BeautifulSoup(resp.text, "html.parser")
        for g in soup.select("div.g"):
            try:
                link_tag = g.select_one("a")
                title_tag = g.select_one("h3")
                snippet_tag = g.select_one("div.VwiC3b") or g.select_one("span.aCOpRe")

                if not link_tag or not title_tag:
                    continue

                href = link_tag.get("href", "")
                if "linkedin.com" not in href:
                    continue

                titulo = title_tag.get_text(strip=True)
                snippet = snippet_tag.get_text(strip=True) if snippet_tag else ""

                # Extraer empresa del título si es posible
                empresa = "N/D"
                if " - " in titulo:
                    parts = titulo.split(" - ")
                    empresa = parts[-1].strip() if len(parts) > 1 else "N/D"
                elif " | " in titulo:
                    parts = titulo.split(" | ")
                    empresa = parts[-1].strip() if len(parts) > 1 else "N/D"

                # Email del snippet
                email = ""
                emails = EMAIL_RE.findall(snippet)
                if emails:
                    email = emails[0]

                job_id = f"li_post_{abs(hash(href))}"
                resultados.append({
                    "id": job_id,
                    "titulo": titulo,
                    "empresa": empresa,
                    "lugar": "Buenos Aires",
                    "url": href,
                    "plataforma": "LinkedIn Post",
                    "fecha_scraping": datetime.now().isoformat(),
                    "descripcion": snippet,
                    "email_contacto": email,
                    "es_post_rrhh": True,
                })
            except Exception:
                continue
    except Exception:
        pass
    return resultados


def buscar_posts() -> list[dict]:
    todos = []
    seen = set()
    for query in GOOGLE_QUERIES:
        resultados = _buscar_google(query)
        for r in resultados:
            if r["id"] not in seen:
                seen.add(r["id"])
                todos.append(r)
        time.sleep(random.uniform(3, 6))
    return todos
