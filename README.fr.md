**[中文](README.md) | [English](README.en.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | Français | [Deutsch](README.de.md) | [Español](README.es.md)**

# DraftSeal

**Laissez l'IA dessiner vos plans d'exécution dans l'AutoCAD déjà ouvert, avec une revue indépendante avant livraison.**

[![GitHub Actions](https://github.com/luomufanye-cloud/draftseal/actions/workflows/checks.yml/badge.svg)](https://github.com/luomufanye-cloud/draftseal/actions/workflows/checks.yml) [![MIT](https://img.shields.io/badge/License-MIT-blue)](LICENSE) [![Release](https://img.shields.io/github/v/release/luomufanye-cloud/draftseal)](https://github.com/luomufanye-cloud/draftseal/releases/latest)

<p>
  <a href="docs/assets/learning-previews/learning-interior-bedroom.png"><img width="365" alt="Guest room and bathroom CAD plan" src="docs/assets/learning-previews/learning-interior-bedroom.png"></a>
  <a href="docs/assets/learning-previews/learning-mechanical-shaft.png"><img width="365" alt="Keyed transmission shaft CAD drawing" src="docs/assets/learning-previews/learning-mechanical-shaft.png"></a>
</p>

```sh
npx github:luomufanye-cloud/draftseal --target claude   # --target codex
```

[Installer et essayer](README.en.md#quick-start) · [Vérifications](README.en.md#verification-you-can-reproduce) · [Périmètre](README.en.md#scope) · [Dessins modifiables](README.md#原创行业参考图展示6-张) · [Groupe QQ **1106423166**](README.en.md#community-and-feedback)

> Ce README est une version résumée. La référence complète se trouve dans [English](README.en.md) et [中文](README.md).

## Pourquoi DraftSeal

| Ce qui compte pour vous | Ce que fait DraftSeal |
| --- | --- |
| **Modifier le DWG déjà ouvert** | Une session MCP persistante est liée à une instance AutoCAD et à son jeton de document. Les fenêtres séparées tournent en parallèle, les écritures d'une même instance sont mises en file d'attente et un mauvais jeton est refusé. [Travail multi-fenêtres](references/cad-task-coordination.md) |
| **L'IA ne valide pas son propre travail** | Un réviseur indépendant ne lit que la demande initiale, les plans sources et les preuves produites. La revue est liée au SHA-256 du fichier final : toute modification ultérieure exige une nouvelle revue. [Livraison et revue indépendante](references/customer-delivery.md) |
| **Plans d'architecture et d'intérieur** | Plans de pièces, plans de finitions sol et plafond, élévations murales, coupes orientées, vues multiples de mobilier et jeux de plans partagés, plus le redessin depuis des plans de référence ou numérisés. [Révisions et jeux de plans](references/shared-project-atlas.md) |
| **Ne changer que ce qui doit changer** | Les modifications ciblées sont d'abord vérifiées en zone de préparation. Les entités hors périmètre sont comparées et tout changement non autorisé bloque l'écriture. |

## Périmètre

| Niveau | Tâche type | Statut actuel |
| :--- | :--- | :--- |
| L1 · Base | Un plan ou une pièce aux cotes explicites | 🟢 Recommandé |
| L2 · Courant | Redessin de référence, modification ciblée, vues multiples de mobilier | 🟢 Recommandé |
| L3 · Combiné | Jeux de plans multi-vues, plans/élévations/coupes liés sur plusieurs pièces | 🟡 Sous conditions, par étapes |
| L4 · Complexe | Un dossier complet de plans d'exécution interdépendants | 🟠 Exploratoire, sans garantie de livraison |
| L5 · Conception | Conception ex nihilo, calcul de structure, contrôle réglementaire complet | 🔴 Hors périmètre |

Les niveaux décrivent la taille de la tâche, pas un taux de réussite garanti. L'IA n'invente pas les cotes critiques manquantes ; les plans destinés à la construction ou à la production doivent être vérifiés par un professionnel qualifié. Voir [capabilities.yaml](capabilities.yaml) pour le niveau vérifié de chaque fonction.

## Vérifications reproductibles

- **Deux instances AutoCAD 2024 sous Windows.** Deux sessions MCP ont écrit 12 lignes et 12 cercles, puis relu poignées, extrémités, centres et rayons. Un jeton de l'autre instance a été refusé. [→](references/release-validation-1.0.md)
- **Révision DXF ciblée.** Sur l'exemple public à deux pièces, l'ouverture `M2` passe de **900 mm à 1000 mm** ; les instantanés des autres entités sont comparés avant et après. [→](examples/two-room.json)
- **Enregistrement et réouverture DWG.** Le script de validation native crée un plan de test, l'enregistre, le rouvre et compare entités, arcs et cotes par poignée. [→](references/native-validation.md)

Les flux DWG natifs nécessitent Windows, un AutoCAD sous licence et une session MCP persistante. Les contrôles DXF hors ligne fonctionnent séparément.

## Démarrage rapide

Node.js 18+ et Git sont requis. Lancez la commande correspondant à votre agent :

```sh
npx github:luomufanye-cloud/draftseal --target codex
npx github:luomufanye-cloud/draftseal --target claude
```

[Télécharger la version 1.0.0](https://github.com/luomufanye-cloud/draftseal/releases/download/v1.0.0/luomu-cad-1.0.0-source.zip), puis la décompresser dans le répertoire de skill `luomu-cad` de l'hôte, avec `SKILL.md` à la racine.

Auto-vérification après installation (Windows PowerShell) :

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\run.ps1 -Action verify
```

Critères de réussite : code de sortie `0`, JSON final `ok=true`, et `artifact_hashes` / `dxf_readback` / `preview_file` tous à `PASS`. Cette étape ne se connecte pas à AutoCAD.

## Communauté et retours

**Groupe QQ : `1106423166`**. Pour un problème reproductible, [ouvrez une issue GitHub](https://github.com/luomufanye-cloud/draftseal/issues/new) avec l'hôte de l'agent, la version d'AutoCAD ou de Python et les étapes de reproduction.

## Licence

Maintenu par [luomufanye-cloud](https://github.com/luomufanye-cloud) sous [licence MIT](LICENSE). Anciennement Luomu CAD ; version stable actuelle **1.0.0**. [Journal des modifications](CHANGELOG.md)
