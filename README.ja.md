**[中文](README.md) | [English](README.en.md) | 日本語 | [한국어](README.ko.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md)**

# DraftSeal

**要件から納品できる CAD 図面まで。AI が各分野の製図慣習に沿って作図し、確認を終えてからお渡しします。**

[![GitHub Actions](https://github.com/luomufanye-cloud/draftseal/actions/workflows/checks.yml/badge.svg)](https://github.com/luomufanye-cloud/draftseal/actions/workflows/checks.yml) [![MIT](https://img.shields.io/badge/License-MIT-blue)](LICENSE) [![Release](https://img.shields.io/github/v/release/luomufanye-cloud/draftseal)](https://github.com/luomufanye-cloud/draftseal/releases/latest)

<p>
  <a href="docs/assets/learning-previews/learning-interior-bedroom.png"><img width="365" alt="Guest room and bathroom CAD plan" src="docs/assets/learning-previews/learning-interior-bedroom.png"></a>
  <a href="docs/assets/learning-previews/learning-mechanical-shaft.png"><img width="365" alt="Keyed transmission shaft CAD drawing" src="docs/assets/learning-previews/learning-mechanical-shaft.png"></a>
</p>

```sh
npx github:luomufanye-cloud/draftseal --target claude   # --target codex
```

[インストール](README.en.md#quick-start) · [検証記録](README.en.md#verification-you-can-reproduce) · [対応範囲](README.en.md#scope) · [編集可能な図面](README.md#原创行业参考图展示6-张) · [QQ グループ **1106423166**](README.en.md#community-and-feedback)

> この README は要約版です。完全なリファレンスは [English](README.en.md) と [中文](README.md) を参照してください。

## なぜ DraftSeal か

| 重視すること | DraftSeal の対応 |
| --- | --- |
| **複数の専門分野を、それぞれの製図慣習で** | 建築・インテリア・ランドスケープ・機械・プロダクトの各分野に図種プロファイルがあり、輪郭・間隔・向き・寸法・線幅を検査します。インテリアでは一つのプロジェクトデータから平面・天井・展開・断面・造作家具図を連動作成できます（[図面セット](references/shared-project-atlas.md)）。[分野別の作図と検証](references/professional-cad.md) |
| **要件から編集可能な図面を直接作成** | 開いている AutoCAD の中で作図・修正します。複数ウィンドウを並行でき、誤った文書トークンは拒否されます。AutoCAD がなければ DXF をオフラインで生成します。参考画像・スキャン・PDF は原図どおりに再作図できます。[マルチウィンドウ運用](references/cad-task-coordination.md) |
| **確認を終えてからお渡し** | 独立レビュー担当は元の依頼・元図・成果物の証跡だけを読みます。レビュー記録は最終ファイルの SHA-256 に紐づき、図面を変更すれば再レビューが必要です。[納品と独立レビュー](references/customer-delivery.md) |
| **修正は変えるべき箇所だけ** | 部分修正はまずステージングで検証し、範囲外の図形をスナップショットと比較します。許可されていない変更があれば書き戻しを拒否します。 |

## 対応範囲

| レベル | 典型的なタスク | 現状 |
| :--- | :--- | :--- |
| L1 · 基本 | 明確な寸法での単一の平面図・部品図 | 🟢 推奨 |
| L2 · 標準 | 参考図トレース、指定部材の部分編集、造作家具の多面図 | 🟢 推奨 |
| L3 · 複合 | 多面図の図面セット、複数室の平面・立面・断面の連動 | 🟡 条件付き、段階的に実行 |
| L4 · 複雑 | 相互に関連する施工図一式 | 🟠 試験段階、確実な納品は保証しません |
| L5 · 専門設計 | ゼロからの設計、構造計算、法規の全面審査 | 🔴 対象外 |

レベルはタスク規模の目安であり、成功率の保証ではありません。重要寸法が欠けていても AI は補いません。施工・生産に使う図面は有資格者の確認が必要です。各機能の検証レベルは [capabilities.yaml](capabilities.yaml) を参照してください。

## 再現可能な検証記録

- **AutoCAD 2024 の 2 インスタンス実機テスト。** 2 つの MCP セッションで直線 12 本と円 12 個を書き込み、ハンドル・端点・中心・半径を読み戻しました。別インスタンスの文書トークンは拒否されました。 [→](references/release-validation-1.0.md)
- **DXF 部分編集の回帰テスト。** 公開の 2 室サンプルで開口 `M2` を **900 mm から 1000 mm** に変更し、他の実体の前後スナップショットを比較します。 [→](examples/two-room.json)
- **DWG の保存と再オープン。** ネイティブ検証スクリプトがテスト図面を作成・保存・再オープンし、ハンドルで実体・円弧・寸法を照合します。 [→](references/native-validation.md)

ネイティブ DWG ワークフローには Windows、ライセンス済み AutoCAD、永続 MCP セッションが必要です。オフライン DXF の自己検査は単独で実行できます。

## クイックスタート

Node.js 18+ と Git が必要です。使用する Agent に合わせて実行してください。

```sh
npx github:luomufanye-cloud/draftseal --target codex
npx github:luomufanye-cloud/draftseal --target claude
```

[固定版 1.0.0 をダウンロード](https://github.com/luomufanye-cloud/draftseal/releases/download/v1.0.0/luomu-cad-1.0.0-source.zip)して、ホストの `luomu-cad` スキルディレクトリに展開し、`SKILL.md` がルートに来るようにすることもできます。

インストール後の自己検査（Windows PowerShell）：

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\run.ps1 -Action verify
```

成功条件：終了コード `0`、最終 JSON が `ok=true`、`artifact_hashes` / `dxf_readback` / `preview_file` がすべて `PASS`。この手順で AutoCAD には接続しません。

## コミュニティとフィードバック

**QQ グループ：`1106423166`**。再現できる問題は [GitHub Issue](https://github.com/luomufanye-cloud/draftseal/issues/new) に、Agent ホスト、AutoCAD または Python のバージョン、再現手順を添えて投稿してください。

## ライセンス

[luomufanye-cloud](https://github.com/luomufanye-cloud) が [MIT ライセンス](LICENSE) で保守しています。旧名 Luomu CAD、現行の安定版は **1.0.0** です。[更新履歴](CHANGELOG.md)
