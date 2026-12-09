---
name: macos-direct-release
description: macOS 直发应用（DMG / Sparkle / GitHub Releases）git-flow 版本发布指引。当需要发布非 App Store 分发的 macOS 应用新版本、启动或完成 git-flow release 分支、核查生产构建标识（去除 Beta 后缀）、撰写中英文版本说明（ReleaseNotes）以及同步官网更新日志时使用。
---

# macOS Direct Release（直发版发布指引）

> 本文档为通用发布技能，适用于采用 `git-flow` + 中英文 `ReleaseNotes/` + GitHub Releases / Sparkle 分发流程的 macOS 项目。项目专属的配置（如工程路径、产品 ID、生产与 Beta 标识）应从当前仓库实际文件读取，切勿硬编码。

---

## 前置条件

在开始发布前，基于当前项目根目录检查：

- 当前分支为 `develop`，工作区干净（`git status` 无未提交变更）
- 已安装 `git-flow`（`git flow version` 可正常执行）
- 若项目配置了自定义 hooks（如 `.githooks`），确认 `git config core.hooksPath` 指向正确目录

---

## 发布步骤

### 第零步：同步本地代码

在执行任何发布操作之前，必须确保本地代码与远端保持一致。

**首先检查工作区状态：**

```bash
git status
```

如果存在未提交的变更，**必须立即停止发布流程**，提示用户处理后再继续：

> ⚠️ 检测到未提交的变更，请先提交或暂存这些变更，然后再重新发起版本发布。

确认工作区干净后，同步远端代码：

```bash
git fetch && git rebase
```

确认本地 `develop` 分支已与 `origin/develop` 保持一致后，再进入下一步。

---

### 第一步：确认待发布内容

先获取上一个版本 tag：

```bash
git describe --tags --abbrev=0
```

查看自上个版本 tag 以来的所有提交：

```bash
git log v<上一版本>..HEAD --pretty=format:"%h %s" --no-merges
```

根据提交记录，整理本次版本更新的内容，区分：

- **新增（New / 新增）**：`feat` 类型的提交
- **改进（Improvements / 改进）**：`refactor`、`perf`、`chore` 等优化类提交
- **修复（Fixes / 修复）**：`fix` 类型的提交

> **注意**：以下类型的提交属于内部变更，**不得**写入用户可见的版本说明：
>
> - CI/CD 相关（如 `fix(ci):`、`chore(ci):`）
> - 构建脚本或本地调试配置相关（如 `fix(scripts):`、`chore(build):`、`build(debug):`）
> - 单元测试相关（如 `test(...):`）
> - 内部文档或 AI 资源配置相关（如 `docs(release):`、`chore(ctxpm):`）
>
> 版本说明只描述用户可感知的功能变化，不暴露内部实现细节。

---

### 第二步：启动 release 分支

```bash
git flow release start v<新版本号>
```

若项目配置了 `post-flow-release-start` hook，会自动完成：

1. 将 Xcode 工程（`*.xcodeproj/project.pbxproj`）中的 `MARKETING_VERSION` 更新为新版本号
2. 生成原始版本说明草稿至 `ReleaseNotes/en/<版本>.md` 和 `ReleaseNotes/zh-Hans/<版本>.md`
3. 提交版本号变更

若项目未配置自动 hook，需手动更新 `MARKETING_VERSION`、创建上述中英文版本说明文件并提交版本号变更。

---

### 第三步：撰写版本说明

Hook 生成的文件通常是原始 commit message，需要改写为用户可读的格式。

**参考格式：**

**英文** `ReleaseNotes/en/<版本>.md`：

```markdown
New

- Support modifying layout shortcuts in Settings
- Added Chinese-English bilingual support

Improvements

- Optimized the tips and logic for update checking

Fixes

- Filter out auxiliary windows to prevent them from being recognized as normal windows
```

**中文** `ReleaseNotes/zh-Hans/<版本>.md`：

```markdown
新增

- 支持在设置中修改布局快捷键
- 新增中英双语支持

改进

- 优化更新检查的提示和逻辑

修复

- 过滤辅助窗口，避免被识别为普通窗口
```

规则：

- 如果本次只有修复类变更，可以只写 `Fixes / 修复` 章节；只有新功能则只写 `New / 新增`，不必强制包含所有章节
- **以用户视角撰写**，描述用户能感知到的变化和收益，而非技术实现
- 不要暴露内部模块名称或 commit 前缀（如 `fix(scripts):`、`fix(statusbar):`）
- 中文版**不能**保留翻译占位注释（如 `<!-- 请根据英文版本翻译以下内容 -->`），否则 `pre-flow-release-finish` hook 会报错阻止发布

> **⏸ 人工确认点 1：版本说明审阅**
>
> AI 完成版本说明的撰写后，**必须暂停并展示最终内容**，等待用户确认后再继续。
> 用户确认的内容包括：
>
> - 英文和中文版本说明是否准确、完整
> - 描述用语是否自然、面向用户
> - 是否遗漏了重要的功能或修复
>
> 收到用户明确的「确认」或「OK」后，才可进入下一步。

---

### 第四步：核查生产配置并完成发布

macOS 直发项目统一通过根目录 `Config.xcconfig` 管理正式版与本地调试版身份（默认值为正式版，通过 `[config=Debug]` 条件配置本地 `Beta` 名称与 `.beta` Bundle ID，避免与已安装正式版发生 TCC 权限冲突）。

在执行 `git flow release finish` 之前，**必须核查 `Config.xcconfig` 及实际展开的 `Release` 构建配置**，确保应用主 target 的 **`Release` 配置**不包含本地调试/Beta 后缀（例如 `.beta`、`Beta`、`Dev`、`*`）：

```bash
xcodebuild -project <Project>.xcodeproj -scheme <Scheme> -configuration Release -showBuildSettings \
  | grep -E '^\s*(INFOPLIST_KEY_CFBundleDisplayName|PRODUCT_BUNDLE_IDENTIFIER|PRODUCT_NAME) = '
```

确认规则：

- **`Release` 配置**：展开后的 `PRODUCT_BUNDLE_IDENTIFIER`、`INFOPLIST_KEY_CFBundleDisplayName` 与 `PRODUCT_NAME` 均为正式生产标识，**不含** `.beta` / `Beta` / `*` 等测试后缀
- **`Debug` 配置**：`Config.xcconfig` 中的 `[config=Debug]` 条目保留 `Beta` / `.beta` 后缀供本地调试，无需为了发布手动删除
- 若发现 `Release` 配置误带了测试/Beta 后缀，必须先修正 `Config.xcconfig`（或 target 对 `Config.xcconfig` 的引用）并提交到 `release/v<新版本号>` 分支后再继续

> **⏸ 人工确认点 2：执行 finish 前最终确认**
>
> 在执行 `git flow release finish` 之前，AI 应向用户确认：
>
> - 即将发布的版本号是否正确
> - `Release` 配置的实际展开标识已确认无 `beta` / `Beta` / `*` 后缀
> - 版本说明是否已通过审阅（确认点 1 已完成）
>
> 收到用户明确的「确认」或「OK」后，才可执行以下命令。

```bash
git flow release finish v<新版本号> -m "v<新版本号>"
```

完成后确认已生成 `v<新版本号>` 标签、`main` 与 `develop` 均已合并更新，并切回 `develop` 分支（如项目在 `Debug` 中区分了本地测试标识，可再用 `-configuration Debug -showBuildSettings` 确认本地调试标识仍正常生效）。

---

### 第五步：推送到远端（需用户确认）

发布流程完成后，`main` 分支会领先 `origin/main` 若干提交。推送操作会影响共享仓库并可能触发 CI 发布流水线，**需由用户明确确认后再执行**：

```bash
git push origin main develop --follow-tags
```

---

### 第六步：同步更新 Bear.Best 官网产品更新日志（如适用）

正式版本发布并推送完成后，若该产品在本地 `Bear.Best` 官网项目中已注册，前往 `Bear.Best` 补充本次版本的双语更新日志：

1. **动态定位 `Bear.Best` 目录**（禁止写死绝对路径）：以当前发布项目根目录为基准，在相邻目录及上下两级目录范围内（例如 `../Bear.Best`、`../../Bear.Best` 等）搜索同时包含 `src/data/productChangelog.ts` 和 `.ctxpm/packages/skills/add-product-changelog/SKILL.md` 的仓库目录。
2. **确认产品 ID**：从 `src/data/productChangelog.ts` 匹配当前产品对应的 `productId`。
3. **复用 `add-product-changelog` skill**：读取并严格遵循 `<Bear.Best>/.ctxpm/packages/skills/add-product-changelog/SKILL.md` 的流程，传入产品 ID、本次版本号（不带前导 `v`）以及已审阅的中英文版本说明（`ReleaseNotes/en/<版本>.md` 和 `ReleaseNotes/zh-Hans/<版本>.md`）。
4. 保留 `add-product-changelog` 的审核与确认关卡：完成写入与校验后向用户展示摘要和 diff，经用户明确确认后再提交到 `develop`、cherry-pick 到 `main` 并推送两个分支。
5. 若本地未找到 `Bear.Best` 目录、该产品未在官网注册，或该仓库当前分支/工作区状态不满足写入条件，在发布汇报中明确说明原因及后续手动补录事项，不要阻塞当前产品的发布收尾。

---

## 常见问题

**Q：`pre-flow-release-finish` 报错提示仍包含翻译占位符？**
A：中文版本说明 `ReleaseNotes/zh-Hans/<版本>.md` 中仍有占位注释，将其删除并完成翻译后重新执行 finish。

**Q：`git flow release finish` 打开编辑器要求输入 tag message？**
A：使用 `-m "v<版本号>"` 参数可跳过编辑器交互，直接指定 tag message。

**Q：如何查看上一个发布的版本号？**
A：执行 `git describe --tags --abbrev=0` 获取最新 tag。
