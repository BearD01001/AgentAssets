# App Store Header 与 Search Results 图片制作说明

这份文档可独立阅读，也可交给其他 AI 执行，适用于为 iOS / iPadOS App 在 App Store Connect 的 **Product Page Information → Header and Search Results** 栏位制作、验证与交付创意素材。

目录：1. 适用范围与使用方式 · 2. App Store Connect 只读核查 · 3. Dedicated 与 Universal 选型 · 4. 安全区优先构图 · 5. 视觉衔接与多语言 · 6. 可复现合成与导出 · 7. 自动化校验与视觉验收 · 8. 可选上传与预览 · 9. 交付规范。

---

## 1. 适用范围与使用方式

`app-store-screenshots` 负责产品页整套竖/横屏截图序列（通常 5–6 张）；本 skill 专注 **Product Page Header**（产品页顶部横幅）与 **Search Results**（搜索结果卡片创意图）。两者的画幅比例、安全区裁切方式和缩略图可读性要求完全不同，通常在主截图定稿后沿用同一套视觉语言制作。

若消费项目使用 `ctxpm`，可在资源提交到远端仓库后安装：

```sh
ctxpm add https://github.com/BearD01001/AgentAssets.git \
  --type skill --name app-store-header-search \
  --source-path skills/app-store-header-search --ref main --entry SKILL.md
ctxpm validate
```

产品专属的文案、应用资源路径、品牌色、设备框与上传状态保留在消费项目工作区（例如 `App Store Screenshots/`），不写入共享仓库。

---

## 2. App Store Connect 只读核查与规格对照

动笔前必须先**只读**查看目标 App 在 App Store Connect 当前可编辑版本的 `Product Page Information → Header and Search Results` 页面及其关联的 Apple 官方规范（`creative-assets-specifications` 与 `asset-best-practices`），不要凭印象硬编码尺寸，也不要在未获明确授权时点击上传、保存或提交审核。

### 核查清单

1. 确认目标版本状态与可编辑性，并检查 `Header` 与 `Search Results` 两个子栏位是否已有资产（`0 of 1` 或已上传）。
2. 检查右上角语言选择器中实际启用的本地化语言（例如 `en-US`、`zh-Hans`、`zh-Hant`）。`Header and Search Results` 按语言独立配置，不同语言互不覆盖。
3. 核对页面提示的支持尺寸与右侧 `Device Preview` 弹窗支持检查的设备类型（如 `iPhone`、折叠屏设备、`iPad`）、`Dark Mode` 与 `Landscape Orientation`。

### 官方规格参考（iOS / iPadOS 27 及以上 App Store 展示位）

| 栏位 / 类型 | 纵横比 | 分辨率（px） | Art Safe Area 安全区 | 图片格式 | 透明度要求 |
| --- | --- | --- | --- | --- | --- |
| **Header（页头）** | `21:9` | `3840 × 1646` | `1646 × 661` @ `(x: 1097, y: 493)` | `.png` | 禁止 alpha / 透明通道 |
| **Search Results（搜索结果）** | `3:2` | `1920 × 1280` 至 `3840 × 2560` | 最大 `2168 × 1030` @ `(x: 836, y: 765)` | `.jpeg`, `.jpg`, `.png` | 禁止 alpha / 透明通道 |
| **Universal（通用单图，可选）** | `16:9` | `5244 × 2950` | `1402 × 962` @ `(x: 1921, y: 660)` | `.png`（仅限 PNG） | 禁止 alpha / 透明通道 |

> 视频规格参考（若将来扩展动态素材）：Header `21:9` `3840 × 1646`，Search Results `3:2` `1920 × 1280`–`3840 × 2560`，均支持 `.mov` / `.m4v` / `.mp4`，`30` 或 `60 fps`，时长 `5–30` 秒；搜索页默认静音且不可取消静音，产品页默认静音但用户可开启声音。

---

## 3. Dedicated 与 Universal 选型决策

虽然 App Store Connect 允许上传一张 `5244 × 2950`（16:9）的 Universal PNG 同时覆盖 Header 与 Search Results，但**优先推荐分别制作 Dedicated Header（`3840 × 1646`）与 Dedicated Search Results（`3840 × 2560`）**：

- **安全区占比差异大**：Universal 的核心安全区仅 `1402 × 962`（仅占 5244 宽度的约 26.7%、2950 高度的约 32.6%），还要兼顾 21:9 极窄页头裁切和 3:2 搜索卡片裁切，左右图文排布非常局促。
- **浏览距离与画幅填充不同**：Header 在产品页顶部铺开，可利用两侧 Auxiliary Art Area 摆放柔和且与主视觉统一的配角设备；Search Results 安全区仅占 `3840 × 2560` 总画布面积约 23%，既需要在安全区内放大主标题与核心设备以兼顾搜索缩略图，也需要合理利用外围 `3:2` 辅助区布置柔和退后的多主题/配角陈列，避免全画幅出现大面积空洞。
- **推荐做法**：Search Results 统一按最大分辨率 **`3840 × 2560` PNG** 导出，保证高分屏与编辑精选位清晰度。

---

## 4. 安全区优先构图法则

Apple 将画布划分为两层：

- **Art Safe Area（核心安全区）**：承载所有关键文字、徽章/标签、人物面部与核心设备主体。**任何关键要素不得触碰或跨出安全区边界。**
- **Auxiliary Art Area（辅助延展区）**：铺陈底色渐变、柔和光晕、光线束、连续装饰丝带、稀疏粒子，以及安全区外围用于平衡画幅密度的配角设备或主题展示帧（适度降低对比/透明度以衬托中央主体）。

### 关键几何与防裁切准则

1. **左文右图（或主次分明）双栏与画幅密度平衡**：
   - 在 **Header (`3840 × 1646`)** 中，安全区为 `x: 1097..2743`、`y: 493..1154`（高 `661 px`）。左半区放简短品牌眉标 + 两行主标题 + 一句副文案 + 1 个功能标签；右半区放核心设备组合（如闭合外屏 + 展开横屏）。两侧翼的配角设备宜与中央主视觉主题呼应（例如左侧展示招牌半开折叠姿态、右侧展示另一角度主界面），并注意折叠屏等宽屏设备预览时右上角硬件/摄像头浮层可能会轻触最右侧出血区。
   - 在 **Search Results (`3840 × 2560`)** 中，安全区为 `x: 836..3004`、`y: 765..1795`（宽 `2168 px`、高 `1030 px`）。由于安全区仅占整张 `3:2` 画布约 23% 面积，应尽量用足安全区高度（更大主标题与双栏设备组合，保留约 40–50 px 上下边距），并在上下及左右外围 Auxiliary Art Area 对称布置 4–6 个柔和退后的功能/主题设备帧（保持垂直 ≥ 60–70 px、水平 ≥ 200 px 净空于安全区外），消除大块空白同时防止安全区裁切误伤。
2. **旋转配角的安全距验算**：
   - 若在 Header 两侧或 Search Results 外围 Auxiliary Art Area 摆放带旋转角度的配角设备，必须按旋转后的外接矩形角点验算与安全区四条边界（如 Header 的 `x = 1097`/`2743`，Search Results 的 `x = 836`/`3004`、`y = 765`/`1795`）的间距，Header 两侧建议保留 **≥ 150 px** 净空，Search Results 上下建议 **≥ 60–70 px**、左右 **≥ 200 px** 净空。
3. **搜索缩略尺度可读性**：
   - 把 Search Results 安全区缩放到约 `380 × 181` 检查：两行主标题仍应清晰可读，主设备里的核心视觉焦点（如角色眼睛、关键界面结构）不被相邻设备遮挡。
4. **内容合规红线（Apple Asset Best Practices）**：
   - 资产必须符合 **4+ 年龄分级**（即使应用本身分级更高）。
   - **禁止**出现具体价格、折扣数字、网址 URL、版权符号（`©` / `®` / `™`）、未经核实的奖项或排名声明、Apple 官方指定称号（如 Editor's Choice / App of the Day / Apple Design Award）、以及其他平台或商店的商标与名称。

---

## 5. 视觉衔接、多语言与文案规范

- **视觉衔接**：直接复用产品主截图集合已核准的基底渐变、光晕色相、丝带曲线、粒子风格、字重层级与官方设备框，让用户从搜索卡片点进产品页时获得一致的视觉体验。
- **文案克制**：Header 与 Search Results 不同于多页功能说明书，只提炼最核心的一句话价值主张；避免长句折行。
- **真实本地化**：
  - 英文采用自然短语；简体与繁体中文使用符合当地习惯的术语（如“壁纸/桌布”“内置/內建”“自定义/自訂”“外屏/外螢幕”），不做简单繁简字形直转。
  - 为各语言分别核对字符宽度、行高与胶囊标签宽度，避免英文过长溢出或中文过挤。

---

## 6. 可复现合成与无透明通道导出

1. **数据与布局分离**：在生成脚本中将 `COPY`（多语言字典）、`SPECS`（画布与安全区坐标）、`FILES`（素材清单）与绘制函数分离；使用固定坐标或固定随机种子，确保重跑任意语言不会破坏其他元素位置。
2. **SVG → PNG 常见坑（macOS `sips`）**：
   - 保持 SVG 特性简洁稳定（`linearGradient`、`radialGradient`、`clipPath`、`feGaussianBlur`、base64 内联图片、系统可用字体如 `Helvetica Neue` / `PingFang SC` / `PingFang TC`），避免 CSS `drop-shadow` 或 `<foreignObject>`。
   - 为模糊滤镜（`<filter>`）设置充足边距（如 `x="-30%" y="-30%" width="160%" height="160%"`），防止设备投影在滤镜边界被硬切出矩形边缘。
3. **强制扁平化为不透明 sRGB PNG**：
   - `sips` 将 SVG 栅格化为 PNG 时通常会保留 alpha 通道。必须再通过 CoreGraphics（`CGColorSpace.sRGB` + `CGImageAlphaInfo.noneSkipLast`，先铺白底再绘制）或等效工具去掉透明通道并写入 `sRGB IEC61966-2.1` 色彩配置。

---

## 7. 自动化校验与视觉验收

### 1) 结构与尺寸校验

运行本 skill 自带的 `scripts/validate_exports.py`（仅依赖 Python 3 标准库）：

```sh
python3 scripts/validate_exports.py path/to/final/en-US/header-3840x1646 --slot header
python3 scripts/validate_exports.py path/to/final/en-US/search-3840x2560 --slot search --size 3840x2560
```

确认每个输出报告均为 `"structural_checks_passed": true`、`has_alpha_or_transparency: false`、`errors: []`。注意：脚本会验证 PNG CRC/区块完整性或 JPEG SOF 尺寸，但**不解码像素，也不验证 ICC 内容**。

### 2) 色彩配置核验（macOS）

```sh
sips -g pixelWidth -g pixelHeight -g hasAlpha -g space -g profile -g format path/to/*.png
```

确认全部导出均为 `hasAlpha: no`、`space: RGB`、`profile: sRGB IEC61966-2.1`、`format: png`（若 Search Results 使用 JPEG 则为 `jpeg`）。

### 3) 安全区联系表与逐图视觉验收

使用 `scripts/preview_safe_zones.py` 生成带虚线安全区框、精确安全区裁切图与紧凑搜索卡片缩略图的审查拼图：

```sh
python3 scripts/preview_safe_zones.py \
  --header path/to/final/en-US/header-3840x1646/header.png \
  --search path/to/final/en-US/search-3840x2560/search-results.png \
  --title "MyApp · en-US" \
  --out path/to/preview/header-search-en-US.png
```

逐张打开**最终原图**与**安全区预览图**核对：
- 虚线安全框是否完整包住全部主文案、标签与核心设备，且边缘有呼吸感；
- 辅区旋转元素与安全区边界是否保持安全距离；
- 叠放设备是否遮挡彼此最核心的画面或角色；
- 所有语言的字号、字距、配色与主截图组保持统一。

---

## 8. 可选：App Store Connect 上传与 Device Preview 核验

仅在用户明确授权上传时执行；“制作素材”不等于“上传”，“上传”也不等于“修改版本文字或提交审核”。

1. 逐语言切换 `Product Page Information` 的语言下拉菜单，分别在 `Header` 与 `Search Results` 子栏位上传对应导出文件。
   - **替换已有资产**：当栏位已为 `1 of 1` 时，`Upload` 与 `Browse Assets` 按钮处于禁用状态；必须先点击 `Remove` 将该栏位重置为 `0 of 1`，再上传新图。
   - **自动持久化与处理完成标志**：App Store Connect 通常在单张 Creative Asset 上传处理完成后自动持久化（若未修改其他文字字段，右上角 `Save` 按钮会保持禁用）。上传刚结束时缩略图可能短暂显示模糊 `data:` 预览与转圈状态；需等待其转为真实的 `https://` 托管缩略图且转圈消失。
2. 等待处理完成后，打开右侧 `Preview`（`Device Preview` 弹窗）：
   - 切换 `Language`（所有已启用语言）；
   - 切换 `App Store` 视图（`Product Page` 与 `Search Results Page`）；
   - 切换 `Select device`（iPhone、折叠/双屏设备、iPad）、`Dark Mode` 与 `Landscape Orientation`，确认深浅模式下可读且无关键元素被 UI 遮罩或裁切。若折叠屏/特定设备的 `Search Results Page` 预览弹窗短暂显示灰色占位框，应以槽位本身的已渲染 `https://` 缩略图与 `iPhone` `Search Results Page` 预览共同核验，不要误判为上传失败。
3. 若 `Save` 按钮处于可点击状态则点击保存，随后**刷新整页**并切换语言再次读回实际预览：确认所有目标语言与栏位均为 `1 of 1`、显示真实 `https://` 缩略图（非本地模糊预览或云朵/转圈占位），且非主语言下没有意外出现回退提示。
4. 交付时清晰区分四种状态：**本地已导出并校验**、**已上传但处理中**、**已保存且预览读回验证通过**、**失败或待用户确认**。

---

## 9. 交付目录与可复现性

建议在目标产品仓库延续以下清晰布局：

```text
App Store Screenshots/
  brief.yaml                                    记录产品、栏位规格、脚本与状态
  generate_header_search.py                     可重复执行的生成脚本
  preview_header_search.py                      安全区联系表生成脚本（或调用 skill 脚本）
  flatten.swift                                 无透明通道 sRGB 扁平化工具
  svg/<locale>/header-3840x1646/header.svg      可编辑源文件
  svg/<locale>/search-3840x2560/search-results.svg
  final/<locale>/header-3840x1646/header.png    最终上传用 PNG
  final/<locale>/header-3840x1646-manifest.json
  final/<locale>/header-3840x1646-validation.json
  final/<locale>/search-3840x2560/search-results.png
  final/<locale>/search-3840x2560-manifest.json
  final/<locale>/search-3840x2560-validation.json
  preview/                                      安全区审查图（仅本地审阅，不上传）
```
