"""Scraper para Computrabajo Argentina."""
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
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}

BASE = "https://ar.computrabajo.com"


def buscar(keywords: list[str]) -> list[dict]:
    ofertas = []
    seen = set()

    for kw in keywords[:6]:  # limitar para no banear
        q = kw.replace(" ", "-")
        url = f"{BASE}/trabajo-de-{q}"
        try:
            resp = requests.get(url, headers=HEADERS, timeout=15)
            if resp.status_code != 200:
                continue
            soup = BeautifulSoup(resp.text, "html.parser")
            articulos = soup.select("article.box_offer")

            for art in articulos:
                try:
                    link_tag = art.select_one("h2 a") or art.select_one("a[data-id]")
                    if not link_tag:
                        continue
                    href = link_tag.get("href", "")
                    if href and not href.startswith("http"):
                        href = BASE + href
                    job_id = href.split("/")[-1] if href else ""
                    if job_id in seen:
                        continue
                    seen.add(job_id)

                    titulo = link_tag.get_text(strip=True)
                    empresa_tag = art.select_one("a.t_company") or art.select_one("p.fs16")
                    empresa = empresa_tag.get_text(strip=True) if empresa_tag else "N/D"
                    lugar_tag = art.select_one("span.location") or art.select_one("p.fs13")
                    lugar = lugar_tag.get_text(strip=True) if lugar_tag else "Argentina"

                    ofertas.append({
                        "id": f"ct_{job_id}",
                        "titulo": titulo,
                        "empresa": empresa,
                        "lugar": lugar,
                        "url": href,
                        "plataforma": "Computrabajo",
                        "fecha_scraping": datetime.now().isoformat(),
                        "descripcion": "",
                    })
                except Exception:
                    continue

        except Exception:
            pass
        time.sleep(random.uniform(2, 4))

    return ofertas


def obtener_descripcion(url: str) -> str:
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        soup = BeautifulSoup(resp.text, "html.parser")
        desc = soup.select_one("div.description") or soup.select_one("div#job_description")
        return desc.get_text(separator="\n", strip=True) if desc else ""
    except Exception:
        return ""
