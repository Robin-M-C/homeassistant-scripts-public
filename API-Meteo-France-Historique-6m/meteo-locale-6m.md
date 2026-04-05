# meteo-locale-6m.py — Capteur météo local pour Home Assistant

Récupère les observations météo en temps quasi-réel depuis une station Météo-France via l'API publique DPObs (données infrahoraires toutes les 6 minutes).

## Prérequis

- Un compte sur le [portail API Météo-France](https://portail-api.meteofrance.fr) avec une clé API souscrite à **DonneesPubliquesObservation**
- L'ID INSEE de la station météo la plus proche (ex : `29178001`)
- Python 3 avec le module `requests` installé sur la machine Home Assistant

```bash
pip3 install requests
```

## Configuration du script

Ouvre `meteo-locale-6m.py` et modifie les deux variables en tête de fichier :

```python
API_KEY = "ta_clé_api"
STATION_ID = "29178001"  # ID INSEE de la station
```

Pour trouver l'ID d'une station proche, utilise l'[API de recherche de stations](https://portail-api.meteofrance.fr/web/fr/api/DonneesPubliquesObservation).

## Données retournées

Le script affiche sur stdout un objet JSON avec les champs suivants :

| Champ | Description | Unité |
|---|---|---|
| `temperature` | Température de l'air | °C |
| `point_de_rosee` | Point de rosée | °C |
| `humidite` | Humidité relative | % |
| `vent_vitesse` | Vitesse moyenne du vent (10 min) | km/h |
| `vent_direction` | Direction du vent | degrés |
| `vent_direction_cardinal` | Direction du vent | N/NNE/NE… |
| `rafale_vitesse` | Vitesse de la rafale maximale | km/h |
| `pression` | Pression atmosphérique à la station | hPa |
| `pression_mer` | Pression ramenée au niveau de la mer | hPa |
| `precipitations` | Précipitations sur la période | mm |
| `heure_mesure` | Horodatage de la mesure (heure locale) | — |

Exemple de sortie :

```json
{
  "temperature": 10.4,
  "point_de_rosee": 6.2,
  "humidite": 75,
  "vent_vitesse": 20.2,
  "vent_direction": 300,
  "vent_direction_cardinal": "ONO",
  "rafale_vitesse": 33.1,
  "pression": 1015.6,
  "pression_mer": 1020.5,
  "precipitations": 0.0,
  "heure_mesure": "05/04/2026 09:12"
}
```

## Intégration Home Assistant

### 1. Copier le script

Place le fichier dans le dossier `config/scripts/` de ton instance Home Assistant :

```
/config/scripts/meteo-locale-6m.py
```

### 2. Ajouter le sensor dans configuration.yaml

```yaml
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
```

Le `scan_interval` est fixé à 360 secondes (6 minutes) pour correspondre à la fréquence de mise à jour des données.

### 3. Créer des sensors secondaires (optionnel)

Pour exposer chaque valeur comme un sensor indépendant avec sa propre unité :

```yaml
template:
  - sensor:
      - name: "Humidité locale"
        state: "{{ state_attr('sensor.meteo_locale', 'humidite') }}"
        unit_of_measurement: "%"
        device_class: humidity

      - name: "Vent local"
        state: "{{ state_attr('sensor.meteo_locale', 'vent_vitesse') }}"
        unit_of_measurement: "km/h"

      - name: "Pression locale"
        state: "{{ state_attr('sensor.meteo_locale', 'pression_mer') }}"
        unit_of_measurement: "hPa"
        device_class: pressure

      - name: "Précipitations locales"
        state: "{{ state_attr('sensor.meteo_locale', 'precipitations') }}"
        unit_of_measurement: "mm"
```

### 4. Redémarrer Home Assistant

Après modification de `configuration.yaml`, redémarre Home Assistant ou recharge la configuration via **Paramètres → Système → Redémarrer**.

## Vérification du fonctionnement

### Tester le script en ligne de commande

Avant de l'intégrer dans Home Assistant, exécute le script directement pour valider la configuration :

```bash
python3 /config/scripts/meteo-locale-6m.py
```

La sortie doit être un JSON valide sur une seule ligne. En cas d'erreur, un champ `error` apparaît :

```json
{"error": "Erreur HTTP 401 ..."}
```

Causes fréquentes :
- **401** : clé API invalide ou expirée
- **404** : ID de station incorrect
- **timeout** : problème réseau ou API indisponible

### Vérifier le sensor dans Home Assistant

Dans **Outils de développement → États**, recherche `sensor.meteo_locale`. Tu dois voir :

- **État** : la température en °C
- **Attributs** : tous les autres champs (humidité, vent, pression…)

Si l'état est `unavailable`, consulte les logs via **Paramètres → Système → Journaux** et filtre sur `command_line`.

### Forcer une mise à jour immédiate

Sans attendre le prochain cycle de 6 minutes, déclenche une actualisation manuelle depuis **Outils de développement → Actions** :

```yaml
action: homeassistant.update_entity
target:
  entity_id: sensor.meteo_locale
```

## Limites de l'API

- **50 requêtes par minute** par clé API (quota largement suffisant avec un scan toutes les 6 min)
- Les données ont un décalage d'environ 30 minutes par rapport au temps réel (délai d'intégration Météo-France)
- Certains champs peuvent être `null` selon l'équipement de la station (visibilité, état du sol, ensoleillement…)
