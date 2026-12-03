---
name: app-store-header-search
description: Design, generate, localize, safe-zone-preview, validate, and optionally upload App Store Connect Product Page Header (21:9, 3840x1646), Search Results (3:2, up to 3840x2560), and Universal (16:9, 5244x2950) creative assets. Use when preparing or verifying App Store Header and Search Results artwork rather than ordinary screenshot sets (use app-store-screenshots) or full release management (use app-store-release).
---

# App Store Header & Search Results

为 App Store 产品页 **Header** 与 **Search Results** 栏位制作协调、多语言、安全区可控且符合 Apple 规范的创意素材。先读 [制作说明](references/production-guide.zh-CN.md)，并用 [制作简报](assets/brief-template.yaml) 在目标产品工作区记录产品依据、栏位尺寸与文案。

## 制作决策

1. **先只读核查 App Store Connect**：先读取目标产品当前可编辑版本的 `Product Page Information` → `Header and Search Results`（两个子栏位、已支持尺寸提示、已配置语言与现有资产状态）以及官方规范链接，不要未核对实时页面就凭记忆写尺寸，也不要未经用户要求直接上传、保存或提交审核。
2. **优先独立栏位（Dedicated）而非通用图（Universal）**：除非用户明确要求只维护单张通用图，否则优先为 **Header（`3840 × 1646`，21:9，PNG）** 与 **Search Results（`3840 × 2560`，3:2，PNG/JPEG）** 分别构图。两者纵横比与构图中心差异较大，独立出图能在宽幅页头和搜索卡片缩略图下都保持清晰主次。
3. **安全区优先构图（Art Safe Area First）**：把 100% 的主标题、副文案、徽章与核心设备/人物严格放进对应栏位的安全区内；外围 Auxiliary Art Area 负责延续背景光影、装饰丝带与饱满度。注意 `3:2` Search Results 安全区仅占总画布面积约 23%，外围若完全留白会显得空旷，宜在安全区外围保留充足净空的前提下布置柔和配角画面或主题陈列；`21:9` Header 两侧配角也应与主视觉主题保持一致，并注意折叠屏设备右上角硬件/摄像头遮挡出血区。
   - **Header (`3840 × 1646`)**：安全区 `1646 × 661` @ `(x: 1097, y: 493)`。
   - **Search Results (`3840 × 2560`)**：安全区最大 `2168 × 1030` @ `(x: 836, y: 765)`。
   - **Universal (`5244 × 2950`)**：安全区 `1402 × 962` @ `(x: 1921, y: 660)`（仅 PNG）。
4. **视觉衔接与内容合规**：沿用产品已定稿的 App Store 截图视觉语言（色彩、字体、设备边框与核心主题）；仅表达已核实的产品能力。遵守 Apple 4+ 内容与文案规范：不放价格、折扣、网址、版权符号、未核实奖项、Apple 官方徽章或竞品平台标识。
5. **可复现源与不透明 sRGB 导出**：保留可编辑源文件（如 SVG/HTML/工程脚本），并将最终图合成到无透明通道的 `sRGB IEC61966-2.1` 画布再导出。

## 验收与交付

同时做结构校验、色彩校验与安全区视觉检查（脚本不替代真实图像与安全区审视）：

```sh
python3 scripts/validate_exports.py /path/to/final/en-US/header-3840x1646 --slot header
python3 scripts/validate_exports.py /path/to/final/en-US/search-3840x2560 --slot search --size 3840x2560
python3 scripts/preview_safe_zones.py \
  --header /path/to/final/en-US/header-3840x1646/header.png \
  --search /path/to/final/en-US/search-3840x2560/search-results.png \
  --title "Product · en-US" \
  --out /path/to/preview/header-search-en-US.png
```

逐张查看完整原图、安全区裁切图与搜索卡片缩略尺度预览：确认无文字裁切、无旋转设备角侵入安全区边界、无 alpha 透明通道、且各语言在浅色与深色展示下均保持清晰可读。

## 可选上传与预览核验

仅在用户明确要求时上传，且只操作已授权版本与语言下的 `Header and Search Results` 栏位。替换已有 `1 of 1` 资产时，需先点击 `Remove` 重置为 `0 of 1` 使 `Upload` 重新可用再上传；Creative assets 上传完成后通常会自动持久化（`Save` 若未改其他字段可保持禁用）。完成后务必刷新页面并逐语言读回，确认槽位渲染出真实 `https://` 缩略图（无模糊 `data:` 预览或转圈加载、且本地化语言下无英文回退提示）。同时用 `Device Preview` 核查各设备、语言、`Dark Mode` 与方向切换（若个别折叠屏 Search Results 预览弹窗暂时显示灰框，以槽位真实渲染图与 `iPhone` 预览为准），并明确区分本地已导出、已上传处理中、已保存验证与待处理状态。
