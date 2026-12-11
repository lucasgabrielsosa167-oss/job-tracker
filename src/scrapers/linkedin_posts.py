"""
Scraper de posts de RRHH en LinkedIn con login automático (Playwright).
Busca publicaciones de reclutadores y páginas de empresa sobre pasantías.
Degrada sin romper si las credenciales no están disponibles.
"""
import os
import time
import random
import re
from datetime import datetime

LINKEDIN_EMAIL = os.environ.get("LINKEDIN_EMAIL", "")
LINKEDIN_PASSWORD = os.environ.get("LINKEDIN_PASSWORD", "")

EMAIL_RE = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b')

# Búsquedas de posts en LinkedIn (sección Content, no Jobs)
SEARCH_QUERIES = [
    "pasantía ingeniería industrial Buenos Aires",
    "pasante ingeniero industrial Argentina",
    "buscamos pasante industrial GBA",
    "trainee ingeniería industrial",
    "PEV Techint ingeniería",
    "INKOMPASS Philip Morris",
]

# Páginas de empresa a revisar
COMPANY_PAGES = [
    ("Techint Group", "https://www.linkedin.com/company/techint-group/posts/"),
    ("Quilmes AB InBev", "https://www.linkedin.com/company/cerveceria-y-malteria-quilmes/posts/"),
    ("Philip Morris", "https://www.linkedin.com/company/pmi/posts/"),
    ("Adecco Argentina", "https://www.linkedin.com/company/adecco-argentina/posts/"),
    ("Randstad Argentina", "https://www.linkedin.com/company/randstad-argentina/posts/"),
    ("Pullmen RRHH", "https://www.linkedin.com/company/pullmen-rrhh/posts/"),
    ("YPF", "https://www.linkedin.com/company/ypf/posts/"),
    ("Arcor", "https://www.linkedin.com/company/arcor/posts/"),
    ("Sanofi Argentina", "https://www.linkedin.com/company/sanofi/posts/"),
    ("Dow Argentina", "https://www.linkedin.com/company/dow/posts/"),
    ("Scania Argentina", "https://www.linkedin.com/company/scania/posts/"),
    ("PepsiCo Argentina", "https://www.linkedin.com/company/pepsico/posts/"),
]

# Palabras clave para detectar que un post es una oferta de pasantía
PALABRAS_OFERTA = [
    "pasant", "trainee", "práctic", "practic", "intern",
    "estudiante", "beca", "graduand", "búsqueda activa",
    "buscamos", "incorporar", "sumar", "se busca",
]

# Palabras que indican que el puesto no aplica
PALABRAS_EXCLUIR = [
    "inglés avanzado", "advanced english", "graduado", "recibido",
    "experiencia requerida", "5 años", "3 años", "2 años",
]


def _delay(min_s=2, max_s=5):
    time.sleep(random.uniform(min_s, max_s))


def _es_oferta_relevante(texto: str) -> bool:
    texto_lower = texto.lower()
    if not any(p in texto_lower for p in PALABRAS_OFERTA):
        return False
    if any(p in texto_lower for p in PALABRAS_EXCLUIR):
        return False
    return True


def _extraer_email(texto: str) -> str:
    matches = EMAIL_RE.findall(texto)
    for m in matches:
        if not any(x in m.lower() for x in ["noreply", "example", "linkedin"]):
            return m
    return ""


def _hacer_login(page):
    """Inicia sesión en LinkedIn. Retorna True si lo logra."""
    try:
        page.goto("https://www.linkedin.com/login", wait_until="domcontentloaded", timeout=30000)
        _delay(1, 2)

        page.fill("#username", LINKEDIN_EMAIL)
        _delay(0.5, 1)
        page.fill("#password", LINKEDIN_PASSWORD)
        _delay(0.5, 1)
        page.click("button[type='submit']")
        page.wait_for_load_state("networkidle", timeout=20000)

        # Verificar que no estamos en CAPTCHA o verificación
        url = page.url
        if "checkpoint" in url or "challenge" in url or "captcha" in url:
            print("    [LinkedIn] Se requiere verificación manual (CAPTCHA/2FA) — saltando")
            return False
        if "feed" in url or "mynetwork" in url or "jobs" in url:
            print("    [LinkedIn] Login exitoso")
            return True
        # Puede estar en /login/password o pantalla de verificación de email
        if "login" in url:
            print("    [LinkedIn] Login falló (URL sigue siendo login)")
            return False
        return True
    except Exception as e:
        print(f"    [LinkedIn] Error en login: {e}")
        return False


def _scrape_search(page, query: str, seen: set) -> list[dict]:
    """Busca posts en LinkedIn con una query y extrae los relevantes."""
    resultados = []
    try:
        q = query.replace(" ", "%20")
        url = (
            f"https://www.linkedin.com/search/results/content/"
            f"?keywords={q}&datePosted=%22past-week%22&sortBy=%22date_posted%22"
        )
        page.goto(url, wait_until="domcontentloaded", timeout=30000)
        _delay(2, 4)

        # Scroll para cargar más resultados
        for _ in range(2):
            page.evaluate("window.scrollBy(0, 800)")
            _delay(1, 2)

        # Extraer posts
        posts = page.query_selector_all("div.search-results__cluster-content li")
        if not posts:
            posts = page.query_selector_all("li.reusable-search__result-container")

        for post in posts[:10]:
            try:
                texto_el = post.query_selector("span.break-words") or post.query_selector("p")
                texto = texto_el.inner_text().strip() if texto_el else ""

                if not texto or not _es_oferta_relevante(texto):
                    continue

                # Autor / empresa
                autor_el = (
                    post.query_selector("span.entity-result__title-text") or
                    post.query_selector("a.app-aware-link span[aria-hidden='true']")
                )
                autor = autor_el.inner_text().strip() if autor_el else "RRHH LinkedIn"

                # Link al post
                link_el = post.query_selector("a.app-aware-link")
                href = link_el.get_attribute("href") if link_el else ""
                if not href:
                    continue

                job_id = f"li_post_{abs(hash(href))}"
                if job_id in seen:
                    continue
                seen.add(job_id)

                email = _extraer_email(texto)
                titulo = texto[:80].replace("\n", " ").strip() + "…"

                resultados.append({
                    "id": job_id,
                    "titulo": titulo,
                    "empresa": autor,
                    "lugar": "Buenos Aires",
                    "url": href if href.startswith("http") else f"https://linkedin.com{href}",
                    "plataforma": "LinkedIn Post",
                    "fecha_scraping": datetime.now().isoformat(),
                    "descripcion": texto[:500],
                    "email_contacto": email,
                })
            except Exception:
                continue
    except Exception as e:
        print(f"    [LinkedIn Search] Error en '{query}': {e}")
    return resultados


def _scrape_company_page(page, empresa: str, url: str, seen: set) -> list[dict]:
    """Extrae posts recientes de una página de empresa."""
    resultados = []
    try:
        page.goto(url, wait_until="domcontentloaded", timeout=30000)
        _delay(2, 3)

        posts = page.query_selector_all("div.update-components-text") or \
                page.query_selector_all("span.break-words")

        for post_el in posts[:5]:
            try:
                texto = post_el.inner_text().strip()
                if not texto or not _es_oferta_relevante(texto):
                    continue

                job_id = f"li_co_{abs(hash(url + texto[:50]))}"
                if job_id in seen:
                    continue
                seen.add(job_id)

                email = _extraer_email(texto)
                titulo = texto[:80].replace("\n", " ").strip() + "…"

                resultados.append({
                    "id": job_id,
                    "titulo": titulo,
                    "empresa": empresa,
                    "lugar": "Buenos Aires",
                    "url": url,
                    "plataforma": "LinkedIn Post",
                    "fecha_scraping": datetime.now().isoformat(),
                    "descripcion": texto[:500],
                    "email_contacto": email,
                })
            except Exception:
                continue
    except Exception as e:
        print(f"    [LinkedIn Page] Error en {empresa}: {e}")
    return resultados


def buscar_posts() -> list[dict]:
    """
    Busca posts de RRHH en LinkedIn con login automático.
    Retorna lista de ofertas encontradas en posts (no en el portal de empleos).
    """
    if not LINKEDIN_EMAIL or not LINKEDIN_PASSWORD:
        print("    [LinkedIn Posts] Sin credenciales — saltando")
        return []

    todos = []
    seen = set()

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("    [LinkedIn Posts] Playwright no instalado — saltando")
        return []

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=True,
                args=[
                    "--no-sandbox",
                    "--disable-blink-features=AutomationControlled",
                    "--disable-dev-shm-usage",
                ],
            )
            context = browser.new_context(
                user_agent=(
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/120.0.0.0 Safari/537.36"
                ),
                viewport={"width": 1280, "height": 800},
                locale="es-AR",
            )
            page = context.new_page()

            # Login
            if not _hacer_login(page):
                browser.close()
                return []

            # 1. Buscar posts por keyword
            for query in SEARCH_QUERIES[:4]:  # limitar para no tardar demasiado
                resultados = _scrape_search(page, query, seen)
                todos.extend(resultados)
                print(f"    [LinkedIn Search] '{query[:30]}…' → {len(resultados)} posts relevantes")
                _delay(3, 6)

            # 2. Revisar páginas de empresa clave
            for empresa, url in COMPANY_PAGES[:6]:  # revisar las 6 más importantes
                resultados = _scrape_company_page(page, empresa, url, seen)
                todos.extend(resultados)
                if resultados:
                    print(f"    [LinkedIn Page] {empresa} → {len(resultados)} posts relevantes")
                _delay(2, 4)

            browser.close()
    except Exception as e:
        print(f"    [LinkedIn Posts] Error general: {e}")

    print(f"    [LinkedIn Posts] Total: {len(todos)} posts de RRHH encontrados")
    return todos
