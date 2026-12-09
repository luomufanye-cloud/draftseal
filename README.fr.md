**[中文](README.md) | [English](README.en.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | Français | [Deutsch](README.de.md) | [Español](README.es.md)**

# DraftSeal

**Du besoin au plan CAO livrable : l'IA dessine selon les conventions de chaque discipline et vérifie tout avant de vous le remettre.**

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
| **Plusieurs disciplines, selon leurs conventions** | Architecture, aménagement intérieur, paysage, mécanique et design produit disposent de profils par type de plan qui contrôlent contours, espacements, orientation, cotes et épaisseurs de trait. En intérieur, plans, plafonds, élévations, coupes et agencements découlent d'un même jeu de données ([jeux de plans](references/shared-project-atlas.md)). [Dessin et contrôle par discipline](references/professional-cad.md) |
| **Des plans modifiables directement à partir du besoin** | Dessinez et modifiez dans l'AutoCAD déjà ouvert : les fenêtres séparées travaillent en parallèle et un jeton de document erroné est refusé. Sans AutoCAD, générez du DXF hors ligne. Images de référence, scans et PDF peuvent être redessinés fidèlement. [Flux multi-fenêtres](references/cad-task-coordination.md) |
| **Vérifié avant de vous être remis** | Un relecteur indépendant ne lit que le cahier des charges d'origine, les plans sources et les preuves du résultat. La revue est liée au SHA-256 du fichier final ; toute modification ultérieure exige une nouvelle revue. [Livraison et revue indépendante](references/customer-delivery.md) |
| **Les révisions ne touchent que ce qui doit changer** | Les modifications ciblées sont d'abord vérifiées en zone de préparation. Les entités hors périmètre sont comparées à des instantanés ; toute modification non autorisée bloque l'écriture. |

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
