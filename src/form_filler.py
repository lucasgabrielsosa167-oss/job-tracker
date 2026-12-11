"""Automatización de postulación en plataformas via Playwright."""
import os
import sys
import time


def _login_computrabajo(page):
    email = os.environ.get("COMPUTRABAJO_EMAIL", "")
    password = os.environ.get("COMPUTRABAJO_PASSWORD", "")
    if not email or not password:
        print("⚠ Faltan COMPUTRABAJO_EMAIL / COMPUTRABAJO_PASSWORD")
        return False

    page.goto("https://ar.computrabajo.com/candidato/login", timeout=30000)
    page.wait_for_load_state("domcontentloaded", timeout=15000)

    # Email
    for sel in ['input[name="email"]', 'input[type="email"]', '#email']:
        try:
            el = page.locator(sel).first
            if el.is_visible(timeout=3000):
                el.fill(email)
                break
        except Exception:
            pass

    # Password
    for sel in ['input[name="password"]', 'input[type="password"]', '#password']:
        try:
            el = page.locator(sel).first
            if el.is_visible(timeout=3000):
                el.fill(password)
                break
        except Exception:
            pass

    # Submit
    for sel in ['button[type="submit"]', 'input[type="submit"]', 'button:has-text("Iniciar")']:
        try:
            btn = page.locator(sel).first
            if btn.is_visible(timeout=3000):
                btn.click()
                break
        except Exception:
            pass

    page.wait_for_load_state("domcontentloaded", timeout=15000)
    if "login" in page.url.lower():
        print("❌ Login fallido — verificar credenciales")
        return False
    print("✅ Login en Computrabajo exitoso")
    return True


def postular_computrabajo(job_url: str, mensaje: str) -> bool:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("❌ Playwright no instalado")
        return False

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=["--no-sandbox"])
        ctx = browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            )
        )
        page = ctx.new_page()

        try:
            if not _login_computrabajo(page):
                return False

            print(f"Yendo al puesto: {job_url}")
            page.goto(job_url, timeout=30000)
            page.wait_for_load_state("domcontentloaded", timeout=15000)
            time.sleep(2)

            # Buscar botón Inscribirme
            clicked = False
            for sel in [
                'a:has-text("Inscribirme")', 'button:has-text("Inscribirme")',
                'a:has-text("Inscribirse")', 'button:has-text("Inscribirse")',
                'a:has-text("Aplicar")',     'button:has-text("Aplicar")',
                '.js-applyBtn', '[data-code="apply"]',
            ]:
                try:
                    el = page.locator(sel).first
                    if el.is_visible(timeout=3000):
                        el.click()
                        clicked = True
                        break
                except Exception:
                    pass

            if not clicked:
                print("⚠ No se encontró botón de inscripción")
                return False

            page.wait_for_load_state("domcontentloaded", timeout=15000)
            time.sleep(2)

            # Carta de presentación
            for sel in [
                'textarea[name="motivation"]', 'textarea[name="carta"]',
                'textarea[name="coverLetter"]',
                'textarea[placeholder*="resentaci"]',
                'textarea[placeholder*="ensaje"]',
                'textarea',
            ]:
                try:
                    el = page.locator(sel).first
                    if el.is_visible(timeout=3000):
                        el.fill(mensaje)
                        print("✅ Carta de presentación completada")
                        break
                except Exception:
                    pass

            # Enviar
            for sel in [
                'button[type="submit"]', 'input[type="submit"]',
                'button:has-text("Enviar")', 'button:has-text("Postularme")',
                'button:has-text("Inscribirme")',
            ]:
                try:
                    btn = page.locator(sel).first
                    if btn.is_visible(timeout=3000):
                        btn.click()
                        page.wait_for_load_state("domcontentloaded", timeout=15000)
                        print("✅ Formulario enviado en Computrabajo")
                        return True
                except Exception:
                    pass

            print("⚠ No se pudo enviar el formulario")
            return False

        except Exception as e:
            print(f"❌ Error en automatización: {e}")
            return False
        finally:
            browser.close()


def postular(plataforma: str, job_url: str, mensaje: str) -> bool:
    pl = plataforma.lower()
    if pl == "computrabajo":
        return postular_computrabajo(job_url, mensaje)
    print(f"⚠ Plataforma '{plataforma}' sin soporte de formulario automático")
    return False
