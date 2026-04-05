# homeassistant-scripts

Collection de scripts et cartes Lovelace indépendants pour Home Assistant.

Chaque dossier est un projet autonome avec sa propre documentation.

---

## Scripts disponibles

### [API-Meteo-France-Historique-6m](API-Meteo-France-Historique-6m/)

Récupère les observations en temps quasi-réel d'une station Météo-France via l'API publique DPObs (données infrahoraires toutes les 6 minutes) et les expose comme sensor dans Home Assistant.

Inclut une carte Lovelace avec bandeau de conditions actuelles et graphiques historiques 48h.

**Dépendances HACS** : [Mushroom](https://github.com/piitaya/lovelace-mushroom) · [ApexCharts Card](https://github.com/RomRider/apexcharts-card)

| Fichier | Description |
|---|---|
| [meteo-locale-6m.py](API-Meteo-France-Historique-6m/meteo-locale-6m.py) | Script Python — sensor `command_line` |
| [meteo-locale-6m.md](API-Meteo-France-Historique-6m/meteo-locale-6m.md) | Documentation du script |
| [meteo-locale-card.yaml](API-Meteo-France-Historique-6m/meteo-locale-card.yaml) | Carte Lovelace |
| [meteo-locale-card.md](API-Meteo-France-Historique-6m/meteo-locale-card.md) | Documentation de la carte |

---

*D'autres scripts seront ajoutés au fur et à mesure.*
