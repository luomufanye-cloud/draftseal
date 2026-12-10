**[中文](README.md) | [English](README.en.md) | [日本語](README.ja.md) | 한국어 | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md)**

# DraftSeal

**요구사항에서 납품 가능한 CAD 도면까지. AI가 분야별 제도 관례에 맞춰 그리고, 확인을 마친 뒤 전달합니다.**

[![GitHub Actions](https://github.com/luomufanye-cloud/draftseal/actions/workflows/checks.yml/badge.svg)](https://github.com/luomufanye-cloud/draftseal/actions/workflows/checks.yml) [![MIT](https://img.shields.io/badge/License-MIT-blue)](LICENSE) [![Release](https://img.shields.io/github/v/release/luomufanye-cloud/draftseal)](https://github.com/luomufanye-cloud/draftseal/releases/latest)

<p>
  <a href="docs/assets/learning-previews/learning-interior-bedroom.png"><img width="365" alt="Guest room and bathroom CAD plan" src="docs/assets/learning-previews/learning-interior-bedroom.png"></a>
  <a href="docs/assets/learning-previews/learning-mechanical-shaft.png"><img width="365" alt="Keyed transmission shaft CAD drawing" src="docs/assets/learning-previews/learning-mechanical-shaft.png"></a>
</p>

```sh
npx github:luomufanye-cloud/draftseal --target claude   # --target codex
```

[설치](README.en.md#quick-start) · [검증 기록](README.en.md#verification-you-can-reproduce) · [적용 범위](README.en.md#scope) · [편집 가능한 도면](README.md#原创行业参考图展示6-张) · [QQ 그룹 **1106423166**](README.en.md#community-and-feedback)

> 이 README는 요약본입니다. 전체 참고 문서는 [English](README.en.md)와 [中文](README.md)를 보세요.

## 왜 DraftSeal인가

| 중요한 점 | DraftSeal의 방식 |
| --- | --- |
| **여러 분야를 각 분야의 제도 관례대로** | 건축·인테리어·조경·기계·제품 디자인마다 도면 유형 프로필이 있어 윤곽·간격·방향·치수·선 굵기를 검사합니다. 인테리어는 하나의 프로젝트 데이터로 평면·천장·입면·단면·가구 도면을 연동해 만들 수 있습니다([도면 세트](references/shared-project-atlas.md)). [분야별 제도와 검증](references/professional-cad.md) |
| **요구사항에서 바로 편집 가능한 도면** | 열려 있는 AutoCAD 안에서 그리고 수정합니다. 여러 창을 병렬로 쓸 수 있고 잘못된 문서 토큰은 거부됩니다. AutoCAD가 없으면 DXF를 오프라인으로 생성합니다. 참고 이미지·스캔·PDF는 원도 그대로 다시 그릴 수 있습니다. [다중 창 워크플로](references/cad-task-coordination.md) |
| **확인을 마친 뒤 전달** | 독립 검토자는 원래 요구사항, 원본 도면, 결과 증거만 읽습니다. 검토 기록은 최종 파일의 SHA-256에 묶이며, 도면이 바뀌면 다시 검토해야 합니다. [납품과 독립 검토](references/customer-delivery.md) |
| **수정은 바꿔야 할 부분만** | 부분 수정은 먼저 스테이징에서 검증하고, 범위 밖 객체를 스냅샷과 비교해 승인되지 않은 변경이 있으면 되쓰기를 거부합니다. |

## 적용 범위

| 단계 | 대표 작업 | 현재 상태 |
| :--- | :--- | :--- |
| L1 · 기본 | 명확한 치수로 그리는 단일 평면도·부품도 | 🟢 권장 |
| L2 · 일반 | 참고 도면 재작도, 지정 부재 부분 수정, 가구 다면도 | 🟢 권장 |
| L3 · 종합 | 다면도 공유 도면 세트, 여러 실의 평면·입면·단면 연동 | 🟡 조건부, 단계별 실행 |
| L4 · 복잡 | 서로 연결된 시공 도면 전체 | 🟠 탐색 단계, 안정적 납품 보장 안 함 |
| L5 · 전문 설계 | 처음부터 설계, 구조 계산, 전면 법규 검토 | 🔴 범위 밖 |

단계는 작업 규모를 가늠하기 위한 것이며 성공률 보장이 아닙니다. 핵심 치수가 없으면 AI가 임의로 채우지 않습니다. 시공·생산용 도면은 자격 있는 전문가의 검토가 필요합니다. 기능별 검증 수준은 [capabilities.yaml](capabilities.yaml)을 기준으로 합니다.

## 재현 가능한 검증 기록

- **AutoCAD 2024 이중 인스턴스 실측.** 두 MCP 세션으로 직선 12개와 원 12개를 쓰고 핸들·끝점·중심·반지름을 다시 읽었습니다. 다른 인스턴스의 문서 토큰은 거부되었습니다. [→](references/release-validation-1.0.md)
- **DXF 부분 수정 회귀 테스트.** 공개된 2실 예제에서 개구부 `M2`를 **900 mm에서 1000 mm**로 바꾸고 다른 엔터티의 전후 스냅샷을 비교합니다. [→](examples/two-room.json)
- **DWG 저장 및 다시 열기.** 네이티브 검증 스크립트가 테스트 도면을 만들고 저장한 뒤 다시 열어 핸들 기준으로 엔터티·호·치수를 대조합니다. [→](references/native-validation.md)

네이티브 DWG 작업에는 Windows, 라이선스가 있는 AutoCAD, 지속 MCP 세션이 필요합니다. 오프라인 DXF 자체 검사는 따로 실행할 수 있습니다.

## 빠른 시작

Node.js 18+와 Git이 필요합니다. 사용하는 Agent에 맞게 실행하세요.

```sh
npx github:luomufanye-cloud/draftseal --target codex
npx github:luomufanye-cloud/draftseal --target claude
```

[고정 버전 1.0.0 다운로드](https://github.com/luomufanye-cloud/draftseal/releases/download/v1.0.0/luomu-cad-1.0.0-source.zip) 후 호스트의 `luomu-cad` 스킬 디렉터리에 풀어 `SKILL.md`가 루트에 오도록 할 수도 있습니다.

설치 후 자체 검사(Windows PowerShell):

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\run.ps1 -Action verify
```

성공 조건: 종료 코드 `0`, 최종 JSON `ok=true`, `artifact_hashes` / `dxf_readback` / `preview_file` 모두 `PASS`. 이 단계는 AutoCAD에 연결하지 않습니다.

## 커뮤니티와 피드백

**QQ 그룹: `1106423166`**. 재현 가능한 문제는 Agent 호스트, AutoCAD 또는 Python 버전, 재현 단계와 함께 [GitHub Issue](https://github.com/luomufanye-cloud/draftseal/issues/new)로 올려 주세요.

## 라이선스

[luomufanye-cloud](https://github.com/luomufanye-cloud)가 [MIT 라이선스](LICENSE)로 관리합니다. 이전 이름은 Luomu CAD이며 현재 안정 버전은 **1.0.0**입니다. [변경 기록](CHANGELOG.md)
