"""Scraper para ZonaJobs Argentina."""
import requests
from bs4 import BeautifulSoup
import time
import random
from datetime import datetime

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "es-AR,es;q=0.9",
}

BASE = "https://www.zonajobs.com.ar"


def buscar(keywords: list[str]) -> list[dict]:
    ofertas = []
    seen = set()

    for kw in keywords[:5]:
        q = kw.replace(" ", "+")
        url = f"{BASE}/trabajo/busqueda?q={q}&tipo_trabajo=pasantia"
        try:
            resp = requests.get(url, headers=HEADERS, timeout=15)
            if resp.status_code != 200:
                continue
            soup = BeautifulSoup(resp.text, "html.parser")
            cards = soup.select("article.aviso") or soup.select("div.aviso")

            for card in cards:
                try:
                    link_tag = card.select_one("a.titulo") or card.select_one("h2 a")
                    if not link_tag:
                        continue
                    href = link_tag.get("href", "")
                    if href and not href.startswith("http"):
                        href = BASE + href
                    job_id = href.split("-")[-1].split(".")[0]
                    if job_id in seen:
                        continue
                    seen.add(job_id)

                    titulo = link_tag.get_text(strip=True)
                    empresa_tag = card.select_one("span.empresa") or card.select_one("p.empresa")
                    empresa = empresa_tag.get_text(strip=True) if empresa_tag else "N/D"
                    lugar_tag = card.select_one("span.location") or card.select_one("span.ubicacion")
                    lugar = lugar_tag.get_text(strip=True) if lugar_tag else "Buenos Aires"

                    ofertas.append({
                        "id": f"zj_{job_id}",
                        "titulo": titulo,
                        "empresa": empresa,
                        "lugar": lugar,
                        "url": href,
                        "plataforma": "ZonaJobs",
                        "fecha_scraping": datetime.now().isoformat(),
                        "descripcion": "",
                    })
                except Exception:
                    continue

        except Exception:
            pass
        time.sleep(random.uniform(2, 4))

    return ofertas
