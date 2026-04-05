# meteo-locale-card.yaml — Carte Lovelace météo locale

Carte Home Assistant affichant les conditions météo en temps réel depuis le capteur `sensor.meteo_locale` (fourni par [meteo-locale-6m.py](meteo-locale-6m.md)).

## Aperçu

La carte est composée de deux éléments empilés :

- **Bandeau de conditions actuelles** : température, heure de mesure, direction et vitesse du vent, humidité, pression — avec une icône et une couleur dynamiques selon les conditions.
- **Grille 2×2 de graphiques 48h** : température, vent & rafales, précipitations, pression & humidité.

## Prérequis

### Intégrations HACS requises

| Intégration | Rôle |
|---|---|
| [Mushroom](https://github.com/piitaya/lovelace-mushroom) | Bandeau de conditions actuelles |
| [ApexCharts Card](https://github.com/RomRider/apexcharts-card) | Graphiques historiques 48h |

Installe ces deux cartes via **HACS → Interface → Dépôts**.

### Sensor requis

Le sensor `sensor.meteo_locale` doit être configuré et fonctionnel. Voir [meteo-locale-6m.md](meteo-locale-6m.md) pour la mise en place complète.

Les attributs utilisés par la carte :

| Attribut | Description |
|---|---|
| `heure_mesure` | Horodatage de la dernière mesure |
| `vent_direction_cardinal` | Direction du vent (N, NNE, NE…) |
| `vent_vitesse` | Vitesse moyenne du vent (km/h) |
| `rafale_vitesse` | Vitesse de la rafale (km/h) |
| `humidite` | Humidité relative (%) |
| `pression_mer` | Pression au niveau de la mer (hPa) |
| `precipitations` | Précipitations sur la période (mm) |

## Installation

### 1. Copier le fichier

Place `meteo-locale-card.yaml` dans le dossier de ton choix sur ton instance Home Assistant (ex : `/config/lovelace/`).

### 2. Ajouter la carte dans un tableau de bord

**Via l'éditeur YAML** (mode brut) : colle directement le contenu de `meteo-locale-card.yaml`.

**Via le bouton + / Ajouter une carte → Carte manuelle** :

```yaml
type: vertical-stack
cards:
  # … colle le contenu du fichier ici …
```

**Via `ui-lovelace.yaml`** si tu gères ton dashboard en YAML :

```yaml
views:
  - title: Météo
    cards:
      - !include lovelace/meteo-locale-card.yaml
```

## Structure de la carte

```
vertical-stack
├── mushroom-template-card       ← conditions actuelles
│     primary   : température
│     secondary : heure · vent · humidité · pression
│     icon      : dynamique (pluie / vent / soleil / nuageux)
│     icon_color: dynamique selon la température
│
└── grid (2 colonnes)
      ├── apexcharts-card  Température (area, °C)
      ├── apexcharts-card  Vent & rafales (area, km/h)
      ├── apexcharts-card  Précipitations (colonne, mm)
      └── apexcharts-card  Pression & humidité (double axe Y)
```

## Personnalisation

### Changer la fenêtre temporelle des graphiques

Remplace `graph_span: 48h` par la valeur souhaitée (`24h`, `7d`, etc.) dans chacun des blocs `apexcharts-card`.

### Changer les couleurs

Chaque série dispose d'une propriété `color` en hexadécimal :

| Graphique | Série | Couleur par défaut |
|---|---|---|
| Température | — | `#ff6b6b` (rouge-orangé) |
| Vent | Rafales | `#ef5350` (rouge) |
| Vent | Vent moyen | `#42a5f5` (bleu) |
| Précipitations | — | `#5c6bc0` (indigo) |
| Pression & humidité | Pression | `#ab47bc` (violet) |
| Pression & humidité | Humidité | `#26a69a` (vert-bleu) |

### Adapter la hauteur des graphiques

La propriété `apex_config.chart.height` est fixée à `120` px. Augmente cette valeur si tu veux des graphiques plus grands.

### Adapter les seuils de couleur de l'icône

Dans la section `icon_color` du mushroom-template-card, les paliers de température sont :

```
< 0 °C  → bleu
< 8 °C  → cyan
< 16 °C → vert clair
< 25 °C → orange
≥ 25 °C → rouge
```

Modifie ces valeurs selon ton climat.
