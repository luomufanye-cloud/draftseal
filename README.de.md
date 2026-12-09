**[中文](README.md) | [English](README.en.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Français](README.fr.md) | Deutsch | [Español](README.es.md)**

# DraftSeal

**Von der Anforderung zur lieferfertigen CAD-Zeichnung: Die KI zeichnet nach den Konventionen des jeweiligen Fachs und prüft alles, bevor Sie es erhalten.**

[![GitHub Actions](https://github.com/luomufanye-cloud/draftseal/actions/workflows/checks.yml/badge.svg)](https://github.com/luomufanye-cloud/draftseal/actions/workflows/checks.yml) [![MIT](https://img.shields.io/badge/License-MIT-blue)](LICENSE) [![Release](https://img.shields.io/github/v/release/luomufanye-cloud/draftseal)](https://github.com/luomufanye-cloud/draftseal/releases/latest)

<p>
  <a href="docs/assets/learning-previews/learning-interior-bedroom.png"><img width="365" alt="Guest room and bathroom CAD plan" src="docs/assets/learning-previews/learning-interior-bedroom.png"></a>
  <a href="docs/assets/learning-previews/learning-mechanical-shaft.png"><img width="365" alt="Keyed transmission shaft CAD drawing" src="docs/assets/learning-previews/learning-mechanical-shaft.png"></a>
</p>

```sh
npx github:luomufanye-cloud/draftseal --target claude   # --target codex
```

[Installieren und testen](README.en.md#quick-start) · [Verifikation](README.en.md#verification-you-can-reproduce) · [Einsatzbereich](README.en.md#scope) · [Bearbeitbare Zeichnungen](README.md#原创行业参考图展示6-张) · [QQ-Gruppe **1106423166**](README.en.md#community-and-feedback)

> Diese README ist eine Kurzfassung. Die vollständige Referenz steht in [English](README.en.md) und [中文](README.md).

## Warum DraftSeal

| Worauf es ankommt | Wie DraftSeal es löst |
| --- | --- |
| **Viele Fachrichtungen, nach ihren Konventionen gezeichnet** | Architektur, Innenausbau, Landschaft, Maschinenbau und Produktdesign haben eigene Planart-Profile, die Konturen, Abstände, Ausrichtung, Bemaßung und Linienstärken prüfen. Im Innenausbau lassen sich Grundrisse, Decken, Ansichten, Schnitte und Möbel aus einem Projektdatensatz ableiten ([Plansätze](references/shared-project-atlas.md)). [Fachgerechtes Zeichnen und Prüfen](references/professional-cad.md) |
| **Bearbeitbare Zeichnungen direkt aus der Anforderung** | Zeichnen und Ändern im geöffneten AutoCAD: getrennte Fenster laufen parallel, ein falsches Dokument-Token wird abgelehnt. Ohne AutoCAD entsteht DXF offline. Referenzbilder, Scans und PDFs lassen sich originalgetreu nachzeichnen. [Mehrfenster-Workflow](references/cad-task-coordination.md) |
| **Geprüft, bevor Sie es erhalten** | Ein unabhängiger Prüfer liest nur den ursprünglichen Auftrag, die Quellzeichnungen und die Ergebnisnachweise. Die Prüfung ist an den SHA-256 der finalen Datei gebunden; jede spätere Änderung braucht eine neue Prüfung. [Übergabe und unabhängige Prüfung](references/customer-delivery.md) |
| **Nur ändern, was sich ändern soll** | Gezielte Änderungen werden zuerst im Staging geprüft. Entitäten außerhalb des Bereichs werden verglichen; jede nicht autorisierte Änderung blockiert das Zurückschreiben. |

## Einsatzbereich

| Stufe | Typische Aufgabe | Aktueller Status |
| :--- | :--- | :--- |
| L1 · Basis | Ein Grundriss oder Bauteil nach expliziten Maßen | 🟢 Empfohlen |
| L2 · Standard | Nachzeichnen, gezielte Bauteiländerung, Möbel-Mehrfachansichten | 🟢 Empfohlen |
| L3 · Kombiniert | Gemeinsame Mehrfachansicht-Plansätze, verknüpfte Grundrisse/Ansichten/Schnitte mehrerer Räume | 🟡 Bedingt, in Etappen |
| L4 · Komplex | Ein vollständiger Satz zusammenhängender Ausführungspläne | 🟠 Experimentell, keine verlässliche Übergabe zugesagt |
| L5 · Fachplanung | Entwurf von Grund auf, Tragwerksberechnung, vollständige Normprüfung | 🔴 Nicht im Umfang |

Die Stufen beschreiben die Aufgabengröße, keine zugesicherte Erfolgsquote. Fehlende kritische Maße erfindet die KI nicht; Pläne für Bau oder Produktion müssen von einer qualifizierten Fachperson geprüft werden. Den verifizierten Stand jeder Funktion zeigt [capabilities.yaml](capabilities.yaml).

## Reproduzierbare Verifikation

- **Zwei AutoCAD-2024-Instanzen unter Windows.** Zwei MCP-Sitzungen schrieben 12 Linien und 12 Kreise und lasen Handles, Endpunkte, Mittelpunkte und Radien zurück. Ein Token der anderen Instanz wurde abgelehnt. [→](references/release-validation-1.0.md)
- **Gezielte DXF-Revision.** Im öffentlichen Zwei-Raum-Beispiel wird die Öffnung `M2` von **900 mm auf 1000 mm** verbreitert; Snapshots der übrigen Entitäten werden vorher und nachher verglichen. [→](examples/two-room.json)
- **DWG speichern und erneut öffnen.** Das native Prüfskript erstellt eine Testzeichnung, speichert und öffnet sie erneut und vergleicht Entitäten, Bögen und Bemaßungen per Handle. [→](references/native-validation.md)

Native DWG-Workflows benötigen Windows, ein lizenziertes AutoCAD und eine persistente MCP-Sitzung. Offline-DXF-Prüfungen laufen unabhängig davon.

## Schnellstart

Benötigt Node.js 18+ und Git. Führen Sie den Befehl für Ihren Agenten aus:

```sh
npx github:luomufanye-cloud/draftseal --target codex
npx github:luomufanye-cloud/draftseal --target claude
```

[Feste Version 1.0.0 herunterladen](https://github.com/luomufanye-cloud/draftseal/releases/download/v1.0.0/luomu-cad-1.0.0-source.zip) und in das `luomu-cad`-Skill-Verzeichnis des Hosts entpacken, sodass `SKILL.md` im Stammverzeichnis liegt.

Selbsttest nach der Installation (Windows PowerShell):

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\run.ps1 -Action verify
```

Erfolgskriterien: Exit-Code `0`, finales JSON `ok=true` und `artifact_hashes` / `dxf_readback` / `preview_file` alle `PASS`. Dieser Schritt verbindet sich nicht mit AutoCAD.

## Community und Feedback

**QQ-Gruppe: `1106423166`**. Reproduzierbare Probleme bitte als [GitHub-Issue](https://github.com/luomufanye-cloud/draftseal/issues/new) mit Agent-Host, AutoCAD- oder Python-Version und Reproduktionsschritten melden.

## Lizenz

Gepflegt von [luomufanye-cloud](https://github.com/luomufanye-cloud) unter der [MIT-Lizenz](LICENSE). Früher Luomu CAD; aktuelle stabile Version **1.0.0**. [Änderungsprotokoll](CHANGELOG.md)
