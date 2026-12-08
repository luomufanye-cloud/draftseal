**[中文](README.md) | [English](README.en.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | Español**

# DraftSeal

**Deja que la IA dibuje planos de obra dentro del AutoCAD que ya tienes abierto, con una revisión independiente antes de la entrega.**

[![GitHub Actions](https://github.com/luomufanye-cloud/draftseal/actions/workflows/checks.yml/badge.svg)](https://github.com/luomufanye-cloud/draftseal/actions/workflows/checks.yml) [![MIT](https://img.shields.io/badge/License-MIT-blue)](LICENSE) [![Release](https://img.shields.io/github/v/release/luomufanye-cloud/draftseal)](https://github.com/luomufanye-cloud/draftseal/releases/latest)

<p>
  <a href="docs/assets/learning-previews/learning-interior-bedroom.png"><img width="365" alt="Guest room and bathroom CAD plan" src="docs/assets/learning-previews/learning-interior-bedroom.png"></a>
  <a href="docs/assets/learning-previews/learning-mechanical-shaft.png"><img width="365" alt="Keyed transmission shaft CAD drawing" src="docs/assets/learning-previews/learning-mechanical-shaft.png"></a>
</p>

```sh
npx github:luomufanye-cloud/draftseal --target claude   # --target codex
```

[Instalar y probar](README.en.md#quick-start) · [Verificación](README.en.md#verification-you-can-reproduce) · [Alcance](README.en.md#scope) · [Planos editables](README.md#原创行业参考图展示6-张) · [Grupo QQ **1106423166**](README.en.md#community-and-feedback)

> Este README es un resumen. La referencia completa está en [English](README.en.md) y [中文](README.md).

## Por qué DraftSeal

| Lo que te importa | Cómo lo resuelve DraftSeal |
| --- | --- |
| **Editar el DWG que ya está abierto** | Una sesión MCP persistente se vincula a una instancia de AutoCAD y a su token de documento. Las ventanas separadas funcionan en paralelo, las escrituras de una misma instancia se encolan y un token incorrecto se rechaza. [Flujo multiventana](references/cad-task-coordination.md) |
| **La IA no aprueba su propio trabajo** | Un revisor independiente solo lee el encargo original, los planos fuente y las evidencias del resultado. La revisión queda ligada al SHA-256 del archivo final, así que cualquier cambio posterior exige una nueva revisión. [Entrega y revisión independiente](references/customer-delivery.md) |
| **Planos de arquitectura e interiorismo** | Plantas de estancias, plantas de acabados de suelo y techo, alzados de muros, secciones orientadas, vistas múltiples de mobiliario y juegos de planos compartidos, además de redibujo desde planos de referencia o escaneados. [Revisiones y juegos de planos](references/shared-project-atlas.md) |
| **Cambiar solo lo que debe cambiar** | Las ediciones acotadas se comprueban primero en un área de preparación. Se comparan las entidades fuera del alcance y cualquier cambio no autorizado bloquea la escritura. |

## Alcance

| Nivel | Tarea típica | Estado actual |
| :--- | :--- | :--- |
| L1 · Básico | Una planta o pieza con cotas explícitas | 🟢 Recomendado |
| L2 · Habitual | Redibujo de referencia, edición acotada de componentes, vistas múltiples de mobiliario | 🟢 Recomendado |
| L3 · Combinado | Juegos de planos multivista, plantas/alzados/secciones enlazados entre estancias | 🟡 Condicional, por etapas |
| L4 · Complejo | Un juego completo de planos de obra interdependientes | 🟠 Exploratorio, sin entrega fiable garantizada |
| L5 · Diseño técnico | Diseño desde cero, cálculo estructural, revisión normativa completa | 🔴 Fuera de alcance |

Los niveles describen el tamaño de la tarea, no una tasa de éxito garantizada. La IA no inventa cotas críticas que falten; los planos para obra o producción deben revisarlos profesionales cualificados. Consulta [capabilities.yaml](capabilities.yaml) para el nivel verificado de cada función.

## Verificación reproducible

- **Dos instancias de AutoCAD 2024 en Windows.** Dos sesiones MCP escribieron 12 líneas y 12 círculos y releyeron identificadores, extremos, centros y radios. Se rechazó un token de la otra instancia. [→](references/release-validation-1.0.md)
- **Revisión DXF acotada.** En el ejemplo público de dos estancias, la abertura `M2` pasa de **900 mm a 1000 mm**; se comparan instantáneas del resto de entidades antes y después. [→](examples/two-room.json)
- **Guardar y reabrir DWG.** El script de validación nativa crea un plano de prueba, lo guarda, lo reabre y compara entidades, arcos y cotas por identificador. [→](references/native-validation.md)

Los flujos DWG nativos requieren Windows, AutoCAD con licencia y una sesión MCP persistente. Las comprobaciones DXF sin conexión funcionan por separado.

## Inicio rápido

Requiere Node.js 18+ y Git. Ejecuta el comando de tu agente:

```sh
npx github:luomufanye-cloud/draftseal --target codex
npx github:luomufanye-cloud/draftseal --target claude
```

[Descargar la versión 1.0.0](https://github.com/luomufanye-cloud/draftseal/releases/download/v1.0.0/luomu-cad-1.0.0-source.zip) y descomprimirla en el directorio de skill `luomu-cad` del host, con `SKILL.md` en la raíz.

Autocomprobación tras instalar (Windows PowerShell):

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\run.ps1 -Action verify
```

Criterios de éxito: código de salida `0`, JSON final `ok=true` y `artifact_hashes` / `dxf_readback` / `preview_file` todos en `PASS`. Este paso no se conecta a AutoCAD.

## Comunidad y comentarios

**Grupo QQ: `1106423166`**. Para problemas reproducibles, [abre un issue en GitHub](https://github.com/luomufanye-cloud/draftseal/issues/new) indicando el host del agente, la versión de AutoCAD o Python y los pasos para reproducirlo.

## Licencia

Mantenido por [luomufanye-cloud](https://github.com/luomufanye-cloud) bajo la [licencia MIT](LICENSE). Antes Luomu CAD; versión estable actual **1.0.0**. [Registro de cambios](CHANGELOG.md)
