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

# CVs disponibles: nombre_archivo → keywords del perfil
CVS_PERFILES = {
    "10_RosarioBus_ControlDeGestion":          ["control gestión", "análisis", "datos", "finanzas"],
    "11_AlbanoCozzuol":                        ["logística", "transporte", "operaciones"],
    "11_Universia_Eficiencia":                 ["eficiencia", "procesos", "mejora continua"],
    "12_LaCaja_Pasantia_Estrategia_Negocios":  ["estrategia", "negocios", "proyectos", "evaluación"],
    "12_VASA_ControlCalidad":                  ["control calidad", "calidad", "iso", "procesos"],
    "13_Nutrien_Compras":                      ["compras", "procurement", "proveedores", "negociación"],
    "13_VASA_Proyectos":                       ["proyectos", "planificación", "gestión proyectos"],
    "14_Dromex":                               ["seguridad", "higiene", "eps", "seguridad industrial"],
    "14_Nutrien_ControlInterno":               ["control interno", "auditoría", "compliance", "riesgos"],
    "15_Adecco_Manufactura":                   ["manufactura", "producción", "planta", "operaciones"],
    "15_Adecco_LogisticaOperaciones":          ["logística", "operaciones", "supply chain", "almacén"],
    "16_LaSerenisima":                         ["alimentos", "producción", "manufactura", "calidad"],
    "16_LouisDreyfus_Pasante_Analitica_Datos": ["analítica", "datos", "excel", "power bi", "análisis"],
    "17_Nutrien_Compras":                      ["compras", "abastecimiento", "materiales"],
    "17_TEConnectivity":                       ["electrónica", "manufacturing", "calidad"],
    "18_Signify":                              ["iluminación", "proyectos", "energía", "sustentabilidad"],
    "19_Ceibos":                               ["industria", "operaciones", "procesos"],
    "19_Greif":                                ["manufactura", "envases", "producción"],
    "20_Scania_Pasante_Logistica":             ["logística", "supply chain", "almacén", "distribución"],
    "21_Universia_Clorox":                     ["consumo masivo", "operaciones", "supply chain"],
    "22_ABInBev_Quilmes_Pasantia_Manufactura": ["manufactura", "producción", "cerveza", "planta", "mejora continua"],
    "23_Sinteplast_Pasantia_Procesos":         ["procesos", "pintura", "calidad", "producción"],
    "24_YPF_Pasantia_Ingenieria":              ["energía", "petróleo", "ingeniería", "proyectos"],
    "25_Ternium_Pasantia_Produccion":          ["acero", "producción", "manufactura", "siderurgia"],
    "26_AXION_PAE_Pasantia_Operaciones":       ["energía", "petróleo", "operaciones", "refinery"],
    "27_ShellSignar":                          ["energía", "combustibles", "operaciones"],
    "28_Bridgestone_Pasantia_Manufactura":     ["manufactura", "neumáticos", "producción", "calidad"],
    "29_Molinos":                              ["alimentos", "producción", "manufactura", "molinos"],
    "30_PhilipMorris":                         ["manufactura", "operaciones", "tabaco", "producción"],
}

# Ruta base de los CVs
CV_DIR = os.path.join(os.path.dirname(__file__), "..", "cvs")

# Gmail para envío
GMAIL_FROM = "lucasgabrielsosa167@gmail.com"

# Plataformas habilitadas
PLATAFORMAS = ["linkedin", "computrabajo", "bumeran", "zonajobs", "indeed"]
