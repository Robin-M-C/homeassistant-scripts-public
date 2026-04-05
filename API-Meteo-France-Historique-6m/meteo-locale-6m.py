"""
Capteur météo local via API Météo-France DPObs (infrahoraire 6 min).
Destiné à être utilisé comme sensor command_line dans Home Assistant.

Exemple de configuration configuration.yaml :

  command_line:
    - sensor:
        name: "Météo locale"
        command: "python3 /config/scripts/meteo-locale-6m.py"
        scan_interval: 360
        value_template: "{{ value_json.temperature }}"
        unit_of_measurement: "°C"
        json_attributes:
          - point_de_rosee
          - humidite
          - vent_vitesse
          - vent_direction
          - vent_direction_cardinal
          - rafale_vitesse
          - pression_mer
          - precipitations
          - heure_mesure
"""

import requests
import json
import sys
from datetime import datetime, timedelta, timezone

# Configuration
API_KEY = "VOTRE_CLE_API_ICI" # Clef API à obtenir sur https://meteofrance.com/api/accueil
STATION_ID = "29178001" # ID de la station météo 
API_URL = "https://public-api.meteofrance.fr/public/DPObs/v1/station/infrahoraire-6m"

DIRECTIONS_CARDINALES = [
    "N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
    "S", "SSO", "SO", "OSO", "O", "ONO", "NO", "NNO",
]

def degres_vers_cardinal(degres):
    if degres is None:
        return None
    index = round(degres / 22.5) % 16
    return DIRECTIONS_CARDINALES[index]

def kelvin_vers_celsius(k):
    if k is None:
        return None
    return round(k - 273.15, 1)

def ms_vers_kmh(ms):
    if ms is None:
        return None
    return round(ms * 3.6, 1)

def pa_vers_hpa(pa):
    if pa is None:
        return None
    return round(pa / 100, 1)

def fetch_meteo_france_data():
    date = datetime.now(timezone.utc) - timedelta(minutes=30)
    params = {
        "id_station": STATION_ID,
        "date": date.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "format": "json",
    }
    try:
        response = requests.get(
            API_URL,
            headers={"apikey": API_KEY},
            params=params,
            timeout=10,
        )
        response.raise_for_status()
        results = response.json()
        return results[0] if results else None
    except requests.exceptions.RequestException as e:
        print(json.dumps({"error": str(e)}))
        sys.exit(1)

raw = fetch_meteo_france_data()
if not raw:
    print(json.dumps({"error": "Aucune donnée disponible"}))
    sys.exit(1)

# Heure de mesure en heure locale Paris (UTC+1 hiver / UTC+2 été)
validity_utc = datetime.fromisoformat(raw["validity_time"].replace("Z", "+00:00"))
validity_locale = validity_utc.astimezone(timezone(timedelta(hours=2)))  # CEST (ajuste si besoin)
heure_mesure = validity_locale.strftime("%d/%m/%Y %H:%M")

output = {
    "temperature": kelvin_vers_celsius(raw.get("t")),
    "point_de_rosee": kelvin_vers_celsius(raw.get("td")),
    "humidite": raw.get("u"),
    "vent_vitesse": ms_vers_kmh(raw.get("ff")),
    "vent_direction": raw.get("dd"),
    "vent_direction_cardinal": degres_vers_cardinal(raw.get("dd")),
    "rafale_vitesse": ms_vers_kmh(raw.get("fxi10")),
    "pression": pa_vers_hpa(raw.get("pres")),
    "pression_mer": pa_vers_hpa(raw.get("pmer")),
    "precipitations": raw.get("rr_per"),
    "heure_mesure": heure_mesure,
}

print(json.dumps(output))
