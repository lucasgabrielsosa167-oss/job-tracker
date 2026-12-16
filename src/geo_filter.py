"""Filtro geográfico: descarta ofertas fuera del radio configurado."""
import math
import re
import time
import requests

# Coordenadas de Berazategui
LAT_REF = -34.7598
LON_REF = -58.2102

# Zonas conocidas dentro del radio (para filtrado rápido sin API)
ZONAS_OK = [
    "berazategui", "quilmes", "bernal", "avellaneda", "lanús", "lanus",
    "lomas de zamora", "banfield", "temperley", "adrogué", "adrogue",
    "monte grande", "ezeiza", "san justo", "la plata", "ensenada",
    "florencio varela", "san francisco solano", "villa dominico",
    "wilde", "dock sud", "villa lugano", "villa riachuelo",
    "pompeya", "villa soldati", "barracas", "san telmo", "montserrat",
    "microcentro", "retiro", "palermo", "belgrano", "nuñez", "nunez",
    "caballito", "flores", "villa crespo", "almagro", "boedo",
    "parque patricios", "parque avellaneda",
    "caba", "capital federal", "gba sur",
    "zona sur", "conurbano sur", "gran buenos aires",
    "remoto", "home office", "híbrido", "hibrido", "remota",
]

# Zonas que están FUERA del radio (para descartar rápido)
ZONAS_LEJOS = [
    # Otras provincias
    "rosario", "córdoba", "cordoba", "mendoza", "tucumán", "tucuman",
    "salta", "jujuy", "santiago del estero", "chaco", "formosa",
    "corrientes", "misiones", "entre ríos", "entre rios",
    "santa fe", "neuquén", "neuquen", "río negro", "rio negro",
    "chubut", "santa cruz", "tierra del fuego",
    "san luis", "san juan", "catamarca", "la rioja",
    # GBA norte / oeste (lejos de Berazategui)
    "zona norte", "gba norte", "pilar", "escobar", "tigre", "campana",
    "zárate", "zarate", "san pedro", "ramallo", "luján", "lujan",
    "mercedes", "morón", "moron", "haedo", "ituzaingó", "ituzaingo",
    "merlo", "general rodríguez", "san miguel", "malvinas argentinas",
    "general sarmiento", "hurlingham", "tres de febrero",
    # PBA interior (lejos pero con "buenos aires" en la provincia)
    "mar del plata", "bahía blanca", "bahia blanca", "tandil", "olavarría",
    "olavarria", "azul", "junín", "junin", "pergamino", "san nicolás",
    "san nicolas", "zárate", "venado tuerto", "mar del tuyú",
    "necochea", "miramar", "quequén", "9 de julio", "bragado",
    "chivilcoy", "lobos", "cañuelas", "las heras", "general paz",
]


def haversine(lat1, lon1, lat2, lon2) -> float:
    """Distancia en km entre dos coordenadas."""
    R = 6371
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlambda/2)**2
    return 2 * R * math.asin(math.sqrt(a))


def geocodificar(lugar: str) -> tuple[float, float] | None:
    """Geocodifica una dirección con Nominatim (gratuito)."""
    try:
        url = "https://nominatim.openstreetmap.org/search"
        params = {"q": f"{lugar}, Argentina", "format": "json", "limit": 1}
        headers = {"User-Agent": "job-tracker-lucas-sosa/1.0"}
        resp = requests.get(url, params=params, headers=headers, timeout=10)
        data = resp.json()
        if data:
            return float(data[0]["lat"]), float(data[0]["lon"])
    except Exception:
        pass
    return None


def esta_dentro_del_radio(lugar: str, radio_km: int = 40) -> bool:
    return distancia_km(lugar, radio_km) <= radio_km


def distancia_km(lugar: str, radio_km: int = 40) -> float:
    """
    Distancia estimada en km desde Berazategui al lugar indicado.
    Retorna 0 para remoto, 999 si fuera del radio conocido.
    """
    lugar_lower = lugar.lower()

    if any(z in lugar_lower for z in ["remoto", "home office", "híbrido", "hibrido", "remota"]):
        return 0

    for zona in ZONAS_LEJOS:
        if zona in lugar_lower:
            return 999

    for zona in ZONAS_OK:
        if zona in lugar_lower:
            # Distancias aproximadas para zonas conocidas
            DIST_APROX = {
                "berazategui": 2, "quilmes": 8, "bernal": 10,
                "avellaneda": 18, "lanús": 15, "lanus": 15,
                "lomas de zamora": 20, "banfield": 22, "temperley": 24,
                "adrogué": 26, "adrogue": 26, "monte grande": 30,
                "ezeiza": 35, "san justo": 35, "la plata": 25,
                "florencio varela": 10, "wilde": 12, "dock sud": 14,
                "barracas": 20, "san telmo": 22, "montserrat": 23,
                "microcentro": 23, "retiro": 25, "palermo": 27,
                "belgrano": 29, "nuñez": 30, "nunez": 30,
                "caballito": 25, "flores": 23, "caba": 23,
                "buenos aires": 23, "capital federal": 23, "gba sur": 20,
            }
            return DIST_APROX.get(zona, 25)

    coords = geocodificar(lugar)
    if coords:
        dist = haversine(LAT_REF, LON_REF, coords[0], coords[1])
        return dist

    # No se pudo geocodificar: si el lugar está vacío o es muy genérico, asumir CABA (~23km)
    # Si tiene contenido específico desconocido, descartar por las dudas
    lugar_stripped = lugar.strip()
    if not lugar_stripped or lugar_stripped.lower() in ("argentina", "buenos aires", "pba"):
        return 23
    return 999
