"""Scraper para Indeed Argentina."""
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

BASE = "https://ar.indeed.com"


def buscar(keywords: list[str]) -> list[dict]:
    ofertas = []
    seen = set()

    for kw in keywords[:5]:
        q = kw.replace(" ", "+")
        url = f"{BASE}/jobs?q={q}&l=Buenos+Aires&jt=internship&radius=40"
        try:
            resp = requests.get(url, headers=HEADERS, timeout=15)
            if resp.status_code != 200:
                continue
            soup = BeautifulSoup(resp.text, "html.parser")
            cards = soup.select("div.job_seen_beacon") or soup.select("div.tapItem")

            for card in cards:
                try:
                    link_tag = card.select_one("h2 a") or card.select_one("a[data-jk]")
                    if not link_tag:
                        continue
                    job_id = link_tag.get("data-jk") or link_tag.get("href", "").split("jk=")[-1]
                    if not job_id or job_id in seen:
                        continue
                    seen.add(job_id)

                    titulo = link_tag.get_text(strip=True)
                    href = f"{BASE}/viewjob?jk={job_id}"

                    empresa_tag = card.select_one("span.companyName") or card.select_one("[data-testid='company-name']")
                    empresa = empresa_tag.get_text(strip=True) if empresa_tag else "N/D"

                    lugar_tag = card.select_one("div.companyLocation") or card.select_one("[data-testid='text-location']")
                    lugar = lugar_tag.get_text(strip=True) if lugar_tag else "Buenos Aires"

                    ofertas.append({
                        "id": f"ind_{job_id}",
                        "titulo": titulo,
                        "empresa": empresa,
                        "lugar": lugar,
                        "url": href,
                        "plataforma": "Indeed",
                        "fecha_scraping": datetime.now().isoformat(),
                        "descripcion": "",
                    })
                except Exception:
                    continue

        except Exception:
            pass
        time.sleep(random.uniform(2, 4))

    return ofertas
