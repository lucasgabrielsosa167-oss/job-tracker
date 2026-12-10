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
    "caba", "buenos aires", "capital federal", "gba sur", "gba",
    "zona sur", "conurbano sur", "gran buenos aires",
    "remoto", "home office", "híbrido", "hibrido", "remota",
]

# Zonas que están FUERA del radio (para descartar rápido)
ZONAS_LEJOS = [
    "rosario", "córdoba", "cordoba", "mendoza", "tucumán", "tucuman",
    "salta", "jujuy", "santiago del estero", "chaco", "formosa",
    "corrientes", "misiones", "entre ríos", "entre rios",
    "santa fe", "neuquén", "neuquen", "río negro", "rio negro",
    "chubut", "santa cruz", "tierra del fuego",
    "san luis", "san juan", "catamarca", "la rioja",
    "zona norte", "gba norte", "pilar", "escobar", "tigre", "campana",
    "zárate", "zarate", "san pedro", "ramallo",
    "luján", "lujan", "mercedes", "morón", "moron", "haedo",
    "ituzaingó", "ituzaingo", "merlo", "general rodríguez",
    "san miguel", "malvinas argentinas",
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
    """True si el lugar está dentro del radio de búsqueda."""
    lugar_lower = lugar.lower()

    # Siempre OK: remoto, híbrido
    if any(z in lugar_lower for z in ["remoto", "home office", "híbrido", "hibrido"]):
        return True

    # Descarte rápido por zonas conocidas lejos
    for zona in ZONAS_LEJOS:
        if zona in lugar_lower:
            return False

    # Aceptación rápida por zonas conocidas cerca
    for zona in ZONAS_OK:
        if zona in lugar_lower:
            return True

    # Geocodificar si no hay match rápido
    coords = geocodificar(lugar)
    if coords:
        dist = haversine(LAT_REF, LON_REF, coords[0], coords[1])
        return dist <= radio_km

    # Si no podemos determinar, incluir (mejor falso positivo que falso negativo)
    return True
