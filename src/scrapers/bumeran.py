"""Scraper para Bumeran Argentina (usa su API JSON interna)."""
import requests
import time
import random
from datetime import datetime

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json",
}

API = "https://www.bumeran.com.ar/empleos-pasantia-busqueda-{query}.html"


def buscar(keywords: list[str]) -> list[dict]:
    ofertas = []
    seen = set()

    for kw in keywords[:5]:
        q = kw.replace(" ", "-").lower()
        url = f"https://www.bumeran.com.ar/empleos-pasantia-busqueda-{q}.html"
        try:
            resp = requests.get(url, headers={
                "User-Agent": HEADERS["User-Agent"],
                "Accept-Language": "es-AR,es;q=0.9",
            }, timeout=15)
            if resp.status_code != 200:
                continue

            from bs4 import BeautifulSoup
            soup = BeautifulSoup(resp.text, "html.parser")

            # Bumeran renderiza cards como <div class="sc-...">
            cards = soup.select("[data-jobid]") or soup.select("article")
            for card in cards:
                try:
                    job_id = card.get("data-jobid", "") or card.get("id", "")
                    if not job_id or job_id in seen:
                        continue
                    seen.add(job_id)

                    titulo_tag = card.select_one("h2") or card.select_one("[class*='title']")
                    titulo = titulo_tag.get_text(strip=True) if titulo_tag else ""
                    if not titulo:
                        continue

                    empresa_tag = card.select_one("[class*='company']") or card.select_one("p")
                    empresa = empresa_tag.get_text(strip=True) if empresa_tag else "N/D"

                    lugar_tag = card.select_one("[class*='location']")
                    lugar = lugar_tag.get_text(strip=True) if lugar_tag else "Buenos Aires"

                    link_tag = card.select_one("a")
                    href = link_tag.get("href", "") if link_tag else ""
                    if href and not href.startswith("http"):
                        href = "https://www.bumeran.com.ar" + href

                    ofertas.append({
                        "id": f"bum_{job_id}",
                        "titulo": titulo,
                        "empresa": empresa,
                        "lugar": lugar,
                        "url": href,
                        "plataforma": "Bumeran",
                        "fecha_scraping": datetime.now().isoformat(),
                        "descripcion": "",
                    })
                except Exception:
                    continue

        except Exception:
            pass
        time.sleep(random.uniform(2, 4))

    return ofertas
