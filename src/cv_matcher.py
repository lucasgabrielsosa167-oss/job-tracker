"""
Motor de matching ATS: elige el mejor CV para cada oferta
y verifica honestamente si Lucas califica.
"""
import re
from typing import Optional
from src.config import CVS_PERFILES, SKILLS, DEAL_BREAKERS, PERFIL

# Requisitos que Lucas NO tiene — si la oferta los exige, se descarta
HARD_REJECTS = {
    # Inglés
    "inglés avanzado", "inglés fluido", "inglés intermedio-avanzado",
    "english advanced", "advanced english", "fluent english",
    "english proficiency", "bilingual",
    # Experiencia excesiva
    "2 años de experiencia", "3 años de experiencia",
    "5 años de experiencia", "2+ años", "3+ años",
    # Graduados
    "graduado", "recibido", "título obtenido",
    "matrícula habilitante", "matriculado",
    # Otras carreras
    "contador", "abogado", "médico", "psicólogo",
    # Carné de conducir que no tiene
    "registro categoria b", "licencia b",
}

# Skills de Lucas (en texto libre para match)
LUCAS_SKILLS = " ".join(SKILLS).lower()


def _tokenize(text: str) -> set[str]:
    text = text.lower()
    text = re.sub(r"[^\w\s]", " ", text)
    tokens = set(text.split())
    # bigrams
    words = text.split()
    for i in range(len(words) - 1):
        tokens.add(f"{words[i]} {words[i+1]}")
    return tokens


def califica(titulo: str, descripcion: str) -> tuple[bool, str]:
    """
    Verifica si Lucas califica para el puesto.
    Retorna (califica: bool, razon: str).
    Honestidad ante todo: si no cumple algo clave, descarta.
    """
    texto = (titulo + " " + descripcion).lower()

    for req in HARD_REJECTS:
        if req in texto:
            return False, f"Requiere: '{req}' — Lucas no cumple"

    # Verificar que sea pasantía / estudiante / trainee
    es_pasantia = any(p in texto for p in [
        "pasant", "trainee", "práctic", "practic", "intern",
        "estudiante", "beca", "graduand", "cursand",
    ])
    if not es_pasantia:
        return False, "No parece ser pasantía/trainee para estudiantes"

    return True, "OK"


def match_score(descripcion: str, cv_keywords: list[str]) -> float:
    """Score 0-1 de cuántos keywords del CV aparecen en la descripción."""
    if not descripcion or not cv_keywords:
        return 0.0
    desc_tokens = _tokenize(descripcion)
    matches = sum(1 for kw in cv_keywords if kw in descripcion.lower())
    return matches / max(len(cv_keywords), 1)


def elegir_cv(titulo: str, descripcion: str) -> Optional[str]:
    """
    Elige el nombre de carpeta del CV más apropiado para el puesto.
    Retorna None si ninguno es claramente mejor.
    """
    texto = (titulo + " " + descripcion).lower()
    mejor_cv = None
    mejor_score = -1.0

    for carpeta, keywords in CVS_PERFILES.items():
        score = match_score(texto, keywords)
        if score > mejor_score:
            mejor_score = score
            mejor_cv = carpeta

    return mejor_cv


def analisis_reclutador(titulo: str, empresa: str, descripcion: str) -> dict:
    """
    Análisis desde la perspectiva de un reclutador:
    - ¿Califica Lucas?
    - ¿Qué CV usar?
    - ¿Qué destacar en el email?
    - Puntuación de match (0-100)
    """
    ok, razon = califica(titulo, descripcion)
    if not ok:
        return {"califica": False, "razon": razon}

    cv_elegido = elegir_cv(titulo, descripcion)
    score = int(match_score(descripcion, SKILLS) * 100)

    # Keywords de la oferta que Lucas tiene
    desc_tokens = _tokenize(descripcion)
    lucas_tokens = _tokenize(LUCAS_SKILLS)
    keywords_match = [kw for kw in SKILLS if kw in descripcion.lower()]

    # Preparar intro personalizada del email
    intro = _generar_intro(titulo, empresa, keywords_match)

    return {
        "califica": True,
        "razon": "OK",
        "cv": cv_elegido,
        "score": max(score, 30),  # mínimo 30 para que siempre haya algo
        "keywords_match": keywords_match[:8],
        "intro_email": intro,
    }


def _generar_intro(titulo: str, empresa: str, keywords: list[str]) -> str:
    nombre = PERFIL["nombre"]
    carrera = PERFIL["carrera"]
    uni = PERFIL["universidad"]
    anio = PERFIL["anio_carrera"]
    promedio = PERFIL["promedio"]

    kw_str = ", ".join(keywords[:4]) if keywords else "procesos industriales"

    return f"""Estimados,

Me dirijo a ustedes en respuesta a la convocatoria de {titulo} en {empresa}.

Soy {nombre}, estudiante avanzado de {carrera} en {uni} ({anio} aprobado, promedio {promedio}/10). También cuento con el título de Técnico Electromecánico (EEST N.°2 Berazategui, 2022).

Mi formación me ha brindado una base sólida en {kw_str}, áreas que considero clave para el rol. Tengo disponibilidad de lunes a viernes en horario de mañana y movilidad propia.

Adjunto mi CV para su consideración. Quedo a disposición para cualquier consulta.

Muchas gracias,
{nombre}
{PERFIL["email"]} | {PERFIL["telefono"]}"""
