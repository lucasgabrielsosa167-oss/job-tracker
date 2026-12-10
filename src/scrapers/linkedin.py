"""Scraper para LinkedIn Jobs (búsqueda pública sin login)."""
import requests
from bs4 import BeautifulSoup
import time
import random
from datetime import datetime
import urllib.parse

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "es-AR,es;q=0.9",
}

BASE = "https://www.linkedin.com/jobs/search"


def buscar(keywords: list[str]) -> list[dict]:
    ofertas = []
    seen = set()

    for kw in keywords[:6]:
        params = {
            "keywords": kw,
            "location": "Buenos Aires, Argentina",
            "distance": "40",
            "f_JT": "I",   # I = Internship
            "sortBy": "DD",
        }
        url = f"{BASE}?{urllib.parse.urlencode(params)}"
        try:
            resp = requests.get(url, headers=HEADERS, timeout=20)
            if resp.status_code != 200:
                # Intentar sin filtro de tipo
                params_alt = {
                    "keywords": kw,
                    "location": "Buenos Aires, Argentina",
                    "distance": "40",
                    "sortBy": "DD",
                }
                resp = requests.get(f"{BASE}?{urllib.parse.urlencode(params_alt)}", headers=HEADERS, timeout=20)
                if resp.status_code != 200:
                    continue

            soup = BeautifulSoup(resp.text, "html.parser")
            cards = soup.select("div.base-card") or soup.select("li.jobs-search__results-list")

            for card in cards:
                try:
                    link_tag = card.select_one("a.base-card__full-link") or card.select_one("a")
                    if not link_tag:
                        continue
                    href = link_tag.get("href", "").split("?")[0]
                    job_id = href.split("-")[-1] if href else ""
                    if not job_id or job_id in seen:
                        continue
                    seen.add(job_id)

                    titulo_tag = card.select_one("h3.base-search-card__title") or card.select_one("h3")
                    titulo = titulo_tag.get_text(strip=True) if titulo_tag else link_tag.get_text(strip=True)

                    empresa_tag = card.select_one("h4.base-search-card__subtitle") or card.select_one("a[data-tracking-control-name*='company']")
                    empresa = empresa_tag.get_text(strip=True) if empresa_tag else "N/D"

                    lugar_tag = card.select_one("span.job-search-card__location")
                    lugar = lugar_tag.get_text(strip=True) if lugar_tag else "Buenos Aires"

                    ofertas.append({
                        "id": f"li_{job_id}",
                        "titulo": titulo,
                        "empresa": empresa,
                        "lugar": lugar,
                        "url": href,
                        "plataforma": "LinkedIn",
                        "fecha_scraping": datetime.now().isoformat(),
                        "descripcion": "",
                    })
                except Exception:
                    continue

        except Exception:
            pass
        time.sleep(random.uniform(3, 6))

    return ofertas


def obtener_descripcion(url: str) -> str:
    """Obtiene la descripción de un job de LinkedIn."""
    try:
        resp = requests.get(url, headers=HEADERS, timeout=20)
        soup = BeautifulSoup(resp.text, "html.parser")
        desc = soup.select_one("div.show-more-less-html__markup")
        return desc.get_text(separator="\n", strip=True) if desc else ""
    except Exception:
        return ""
