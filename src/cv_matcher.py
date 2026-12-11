"""
Motor de análisis de ofertas: área, ATS score, mensaje sugerido.
Sin selección de CV — el usuario aplica manualmente.
"""
import re
from src.config import SKILLS, PERFIL

HARD_REJECTS = {
    "inglés avanzado", "inglés fluido", "inglés intermedio-avanzado",
    "english advanced", "advanced english", "fluent english",
    "english proficiency", "bilingual",
    "2 años de experiencia", "3 años de experiencia",
    "5 años de experiencia", "2+ años", "3+ años",
    "graduado", "recibido", "título obtenido",
    "matrícula habilitante", "matriculado",
    "contador", "abogado", "médico", "psicólogo",
    "registro categoria b", "licencia b",
}

AREAS_KEYWORDS = {
    "Manufactura": [
        "manufactura", "producción", "planta", "mejora continua", "lean", "kaizen",
        "5s", "calidad", "iso", "alimentos", "acero", "neumáticos", "envases",
        "procesos productivos", "operador", "pintura", "siderurgia",
    ],
    "Logística": [
        "logística", "supply chain", "almacén", "distribución", "transporte",
        "inventario", "stock", "cadena de suministro", "consumo masivo",
        "warehouse", "abastecimiento logístico",
    ],
    "Compras": [
        "compras", "procurement", "proveedores", "negociación", "sourcing",
        "abastecimiento", "materiales", "licitación", "cotización", "contratos",
    ],
    "Proyectos": [
        "proyectos", "planificación", "control gestión", "análisis", "datos",
        "excel", "power bi", "estrategia", "evaluación proyectos", "van", "tir",
        "control interno", "auditoría", "finanzas", "presupuesto", "reporting",
        "analítica", "business intelligence",
    ],
    "Energía": [
        "energía", "petróleo", "oil", "gas", "refinery", "refinería", "combustibles",
        "sustentabilidad", "renovable", "eléctrica", "utilities",
    ],
}

EMAIL_RE = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b')
LUCAS_SKILLS = " ".join(SKILLS).lower()


def _tokenize(text: str) -> set[str]:
    text = text.lower()
    text = re.sub(r"[^\w\s]", " ", text)
    tokens = set(text.split())
    words = text.split()
    for i in range(len(words) - 1):
        tokens.add(f"{words[i]} {words[i+1]}")
    return tokens


def califica(titulo: str, descripcion: str) -> tuple[bool, str]:
    texto = (titulo + " " + descripcion).lower()
    for req in HARD_REJECTS:
        if req in texto:
            return False, f"Requiere: '{req}' — Lucas no cumple"
    es_pasantia = any(p in texto for p in [
        "pasant", "trainee", "práctic", "practic", "intern",
        "estudiante", "beca", "graduand", "cursand",
    ])
    if not es_pasantia:
        return False, "No parece ser pasantía/trainee para estudiantes"
    return True, "OK"


def clasificar_area(titulo: str, descripcion: str) -> str:
    texto = (titulo + " " + descripcion).lower()
    mejor_area = "General"
    mejor_score = 0
    for area, keywords in AREAS_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in texto)
        if score > mejor_score:
            mejor_score = score
            mejor_area = area
    return mejor_area


def extraer_email(descripcion: str) -> str:
    matches = EMAIL_RE.findall(descripcion)
    # Excluir emails genéricos o de plataformas
    for m in matches:
        if not any(x in m.lower() for x in ["noreply", "example", "linkedin", "computrabajo"]):
            return m
    return ""


def match_score(descripcion: str) -> int:
    if not descripcion:
        return 30
    matches = sum(1 for kw in SKILLS if kw in descripcion.lower())
    return max(int(matches / max(len(SKILLS), 1) * 100), 30)


def generar_asunto(titulo: str) -> str:
    return f"Postulación — {titulo} — Lucas Gabriel Sosa"


def generar_mensaje(titulo: str, empresa: str, keywords: list[str]) -> str:
    nombre = PERFIL["nombre"]
    carrera = PERFIL["carrera"]
    uni = PERFIL["universidad"]
    anio = PERFIL["anio_carrera"]
    kw_str = ", ".join(keywords[:4]) if keywords else "procesos industriales"
    return (
        f"Estimados,\n\n"
        f"Mi nombre es {nombre} y me comunico con ustedes para postularme "
        f"a la posición de {titulo} en {empresa}.\n\n"
        f"Soy estudiante de {anio} de {carrera} en la {uni} y cuento además con el "
        f"título de Técnico Electromecánico. A lo largo de mi formación he desarrollado "
        f"conocimientos en {kw_str}, que considero relevantes para el puesto.\n\n"
        f"Adjunto mi CV para que puedan conocer mi perfil con mayor detalle. "
        f"Quedo a su disposición ante cualquier consulta y agradezco de antemano "
        f"el tiempo dedicado a mi postulación.\n\n"
        f"Saludos cordiales,\n"
        f"{nombre}\n"
        f"{PERFIL['email']} | {PERFIL['telefono']}"
    )


def analisis_reclutador(titulo: str, empresa: str, descripcion: str) -> dict:
    ok, razon = califica(titulo, descripcion)
    if not ok:
        return {"califica": False, "razon": razon}

    keywords_match = [kw for kw in SKILLS if kw in descripcion.lower()]
    score = match_score(descripcion)
    area = clasificar_area(titulo, descripcion)
    email = extraer_email(descripcion)
    asunto = generar_asunto(titulo)
    mensaje = generar_mensaje(titulo, empresa, keywords_match)

    return {
        "califica": True,
        "razon": "OK",
        "score": score,
        "keywords_match": keywords_match[:8],
        "area": area,
        "email_contacto": email,
        "asunto_sugerido": asunto,
        "mensaje_sugerido": mensaje,
    }
