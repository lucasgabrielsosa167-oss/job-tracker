# ============================================================
# CONFIGURACIÓN CENTRAL — Lucas Gabriel Sosa
# ============================================================
import os

PERFIL = {
    "nombre":        "Lucas Gabriel Sosa",
    "email":         "lucasgabrielsosa167@gmail.com",
    "telefono":      "11 4072-9438",
    "dni":           "44960098",
    "domicilio":     "Juan María Gutiérrez 1234, Berazategui, Buenos Aires, B1884",
    "linkedin":      "https://linkedin.com/in/lucas-sosa-533140257",
    "carrera":       "Ingeniería Industrial",
    "universidad":   "UTN FRLP",
    "anio_carrera":  "5.° año",
    "egreso_est":    "Diciembre 2027",
    "promedio":      "7,70",
    "titulo_tec":    "Técnico Electromecánico — EEST N.°2 Berazategui (2022)",
    "ingles":        "A2",   # básico
    "disponibilidad":"Lunes a viernes, turno mañana/mediodía (cursada 17–23h)",
    "movilidad":     "moto propia, Registro A.1",
    # Coordenadas de tu domicilio
    "lat":           -34.7598,
    "lon":           -58.2102,
}

# Radio máximo de búsqueda (km)
RADIO_KM = 40

# Palabras clave de búsqueda
KEYWORDS_BUSQUEDA = [
    "pasante ingeniería industrial",
    "pasantía ingeniería industrial",
    "trainee ingeniería industrial",
    "estudiante ingeniería industrial",
    "pasante manufactura",
    "pasante producción",
    "pasante logística",
    "pasante proyectos",
    "pasante operaciones",
    "pasante supply chain",
    "pasante mejora continua",
    "pasante control calidad",
    "pasante electromecánica",
    "pasante mantenimiento",
    "pasante energía",
    "pasante industria",
    "práctica profesional ingeniería",
    "beca ingeniería industrial",
]

# Requisitos que Lucas NO cumple → filtrar ofertas que los exijan
DEAL_BREAKERS = [
    "inglés avanzado",
    "english advanced",
    "advanced english",
    "inglés fluido",
    "graduado",
    "recibido",
    "matrícula habilitante",
    "5 años experiencia",
    "3 años experiencia",
    "2 años experiencia",
]

# Skills reales de Lucas (para el matching ATS)
SKILLS = [
    "ingeniería industrial",
    "mejora continua",
    "lean manufacturing",
    "kaizen",
    "5s",
    "resolución de problemas",
    "excel",
    "power bi",
    "autocad",
    "solidworks",
    "investigación operativa",
    "gestión de proyectos",
    "control de calidad",
    "logística",
    "supply chain",
    "producción",
    "manufactura",
    "operaciones",
    "electromecánica",
    "mantenimiento",
    "técnico electromecánico",
    "trabajo en equipo",
    "proactividad",
    "análisis de datos",
    "indicadores kpi",
    "procesos industriales",
]

# CVs por área (sin nombre de empresa — genéricos)
CVS_PERFILES = {
    "area_manufactura": [
        "manufactura", "producción", "planta", "mejora continua", "lean", "kaizen",
        "5s", "operario", "calidad", "iso", "alimentos", "acero", "siderurgia",
        "neumáticos", "envases", "pintura", "procesos productivos",
    ],
    "area_logistica": [
        "logística", "supply chain", "almacén", "distribución", "transporte",
        "inventario", "stock", "cadena de suministro", "consumo masivo",
        "abastecimiento logístico", "warehouse",
    ],
    "area_compras": [
        "compras", "procurement", "proveedores", "negociación", "sourcing",
        "abastecimiento", "materiales", "licitación", "cotización", "contratos",
    ],
    "area_proyectos": [
        "proyectos", "planificación", "control gestión", "análisis", "datos",
        "excel", "power bi", "estrategia", "evaluación proyectos", "van", "tir",
        "control interno", "auditoría", "finanzas", "presupuesto", "reporting",
        "analítica", "business intelligence",
    ],
    "area_energia": [
        "energía", "petróleo", "oil", "gas", "refinery", "refinería", "combustibles",
        "sustentabilidad", "renovable", "eléctrica", "utilities", "plantas de energía",
    ],
    "area_general": [
        "ingeniería industrial", "estudiante", "pasantía", "trainee", "junior",
        "operaciones", "industria", "electromecánica", "mantenimiento", "técnico",
    ],
}

# Ruta base de los CVs
CV_DIR = os.path.join(os.path.dirname(__file__), "..", "cvs")

# Gmail para envío
GMAIL_FROM = "lucasgabrielsosa167@gmail.com"

# Plataformas habilitadas
PLATAFORMAS = ["linkedin", "computrabajo", "bumeran", "zonajobs", "indeed"]
