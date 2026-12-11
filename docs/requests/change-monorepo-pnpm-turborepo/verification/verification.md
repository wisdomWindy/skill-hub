# Verification：pnpm + Turborepo 架构迁移

- 验证对象：`spec/spec.md` 的 AC-1..AC-10
- 执行依据：`execution/changelog.md`
- 验证环境：Windows / Node v26.13.1 / pnpm 11.28.5 / turbo 2.11.14

---

## 1. 验收标准逐项结果

| AC | 标准 | 验证方式 | 结果 | 证据 |
|----|------|---------|------|------|
| AC-1 | `pnpm install` 成功，`pnpm-lock.yaml` 存在，`package-lock.json` 不存在 | 实跑 | **pass** | 首次 `pnpm install` 退出 1（`ERR_PNPM_IGNORED_BUILDS`，见 D-3），`pnpm approve-builds esbuild` 后复跑退出 0："Already up to date / Done in 416ms"；`Test-Path pnpm-lock.yaml = True`，`package-lock.json = False` |
| AC-2 | `pnpm test` 7 个测试文件全通过 | 实跑 turbo | **pass** | `@skill-hub/content` 3 文件 / 7 用例通过；`@skill-hub/web` 4 文件 / 12 用例通过；合计 7 文件 / 19 用例 / 0 失败，turbo 2 tasks successful |
| AC-3 | `pnpm typecheck` 通过 | 实跑 turbo | **pass** | `@skill-hub/content:typecheck`（`tsc --noEmit`）与 `@skill-hub/web:typecheck`（`vue-tsc`）均成功；`Tasks: 2 successful, 2 total` |
| AC-4 | `pnpm build` 产出 `apps/web/dist/index.html` | 实跑 turbo | **pass** | `[vite-ssg] Build finished`；`apps/web/dist` 共 10 个文件，含 `index.html` |
| AC-5 | `BASE_PATH=/skill-hub/ pnpm build` 通过且产物带前缀 | 实跑 + 产物检查 | **pass** | 构建退出 0 且 `Cached: 0`（缓存键未复用）；`dist/index.html` 内 `src="/skill-hub/assets/app-CJWRVqWQ.js"`、`href="/skill-hub/assets/app-DEiJxuIn.css"` |
| AC-6 | 产物页数与技能记录数与迁移前一致 | 产物清单 + 内容测试 | **pass** | 迁移前基线：7 页 / 10 文件；迁移后：7 页 / 10 文件。7 个页面体积逐一相同（11.60 / 12.28 / 7.68 / 7.68 / 7.74 / 6.37 / 7.66 KiB）。5 个技能详情页存在；内容测试断言记录数 5、`agent-frontend-agent-framework` 存在且 `...-verify` 不存在、分类与站点配置对齐 |
| AC-7 | workflow 满足 spec 5.6 全部条款 | 契约测试 + 人工核对 | **pass** | `static-delivery-workflow.test.ts` 通过；逐条断言 `pnpm/action-setup@v4`、`version: 11.28.5`、`cache: pnpm`、`pnpm install --frozen-lockfile`、`pnpm build`、`BASE_PATH: /${{ github.event.repository.name }}/`、`path: ./apps/web/dist`、`upload-pages-artifact@v3`、`deploy-pages@v4`、`environment: github-pages`；不含 `npm ci` / `peaceiris` / `publish_branch` |
| AC-8 | README 与实现一致 | 文档对照 + 正则检查 | **pass** | README 新增「Repository Layout」；安装 / 验证 / 部署命令与脚本一一对应；`\bnpm (ci\|run\|install)` 在 README 与 workflow 中 0 命中 |
| AC-9 | 根目录无 `src/`、`vite.config.ts`、`tsconfig.app.json`、`package-lock.json` 等残留 | 文件检查 | **pass** | `src`、`dist`、`vite.config.ts`、`tsconfig.json`、`tsconfig.app.json`、`package-lock.json`、`tsconfig.app.tsbuildinfo` 全部 `exists=False` |
| AC-10 | 包内 import 可解析，无 alias 残留 | 全仓搜索 | **pass** | `apps` + `packages` 内 `@/content`、`@/types/content`、`@/types/skill` 命中为 `none`；两包 typecheck 通过证明解析真实可用 |

## 2. 附加验证（spec 未逐条列出，但属 spec 5.2 / 4.4 合同）

### 2.1 turbo 跨包缓存键（spec 4.4 / ADR-2）

| 场景 | 期望 | 实测 |
|------|------|------|
| 修改 `packages/content/src/index.ts` 后 build | cache miss | `@skill-hub/web:build: cache miss, executing d37428879247ceca` ✅ |
| 恢复文件后 build | cache hit | `cache hit, replaying logs 4daafbc6e8acae49` ✅ |
| 新增 `_data/.turbo-input-probe` 后 build | cache miss | `cache miss, executing d0ce9079e42ac7ee` ✅ |
| 删除探针后 build | cache hit | `cache hit, replaying logs 4daafbc6e8acae49` ✅ |

探针文件已删除，`packages/content/src/index.ts` 已按字节还原（767 bytes，与原始一致）。

### 2.2 测试基线对比（迁移未使结果退化）

| 指标 | 迁移前（npm） | 迁移后（pnpm + turbo） |
|------|--------------|----------------------|
| 测试文件 | 7（1 failed / 6 passed） | 7（7 passed） |
| 用例 | 19（3 failed / 16 passed） | 19（19 passed） |
| 失败来源 | `theme.test.ts` 3 例，Node 26 Web Storage 遮蔽 jsdom | 无 |

> 迁移前基线失败经根因定位为 Node 26 实验性 Web Storage 全局（`--no-experimental-webstorage` 可复现修复），非仓库逻辑缺陷；该修复以条件化 worker `execArgv` 落到 `apps/web/vite.config.ts`，仅在检测到该遮蔽时生效，Node 24（CI）不受影响。

## 3. 反向 source-grounding 审计

从实际 diff 反向枚举，确认**不存在**新增 / 修改的字段、文案、控件、交互、分支、状态、默认值、校验、权限、导航、API / payload 语义、状态映射、埋点：

| 变更类别 | 是否为产品可见内容 | 说明 |
|---------|------------------|------|
| 根 `package.json` 脚本与依赖 | 否（工程配置） | `product-content delta: none` |
| `turbo.json` / `pnpm-workspace.yaml` / `tsconfig.base.json` | 否 | `none` |
| 12 个 `apps/web` 源文件 | 否 | 仅 import 行，无逻辑 / 文案 / 模板改动 |
| 8 个 `packages/content` 源文件 | 否 | 仅 import 路径与 `_data` 相对层级；函数与类型定义逐字未变 |
| `deploy.yml` | 否 | `none` |
| `README.md` | 否 | 实现文档，非产品界面文案 |
| `apps/web/vite.config.ts` | 否 | 测试运行时配置 |

结论：`source grounding compliance: pass`。

## 4. spec ↔ plan ↔ 实现 颗粒度一致性

| 检查 | 结果 |
|------|------|
| spec 4.3 脚本表 ↔ 根/web/content `package.json` 实际脚本 | 一致（根 6 个脚本、web 6 个、content 2 个） |
| spec 4.4 turbo 任务表 ↔ `turbo.json` | 一致（5 个任务，`build.env=[BASE_PATH]`，三任务共享 `inputs`） |
| spec 4.5 公开 API 清单 ↔ `packages/content/src/index.ts` | 一致（4 个函数 + 13 个类型，显式列举，无 `export *`） |
| spec 4.6 数据路径 ↔ 实际 import | 一致（`../../../../_data/config.yaml?raw`、`../../../../_data/real-skills/**/SKILL.yaml`） |
| spec 5.6 workflow 条款 ↔ `deploy.yml` | 一致（7 组断言全绿） |
| spec 第 11 节允许改动清单 ↔ `git status` | 一致（业务逻辑文件仅 import 行；`.agents/**` 为会话前既有改动，未触碰） |

## 5. TypeScript context 合规

| 检查 | 结果 |
|------|------|
| governing tsconfig 已读取 | `tsconfig.base.json` → `apps/web/tsconfig.json` → `tsconfig.app.json`；`tsconfig.base.json` → `packages/content/tsconfig.json` |
| `@/*` 仅存在于 web | 确认，包内无 alias |
| 声明来源已读取 | `apps/web/src/env.d.ts`、`apps/web/src/types/vendor.d.ts`、`vite/client`（`*?raw`） |
| 未放宽 strict / 未用 `any` 绕过 | 确认 |

## 6. self-healing 评估

| 项 | 结果 |
|----|------|
| 迭代次数 | 2（上限 7） |
| 同一 blocker 连续失败 | 0（上限 2） |
| 未闭环 blocker | 0 |
| 本轮是否产生新证据 | 是（缓存键探针、基线对比、逐页体积比对） |
| self-healing loop compliance | **pass** |

缺陷分类与回流目标：D-1 runtime-error → execute(T7)；D-2 technical-debt-blocker → execute(T5)；D-3 build-config-error → execute(T6)；D-4 code-organization-error → execute(T4)。全部已闭环。

## 7. 结论

**AC-1..AC-10 全部 pass。** 无未闭环 blocker，可进入 review。

## 8. 测量维度说明（避免单指标结论）

| 已测量 | 未测量 / 有意排除 |
|--------|------------------|
| 安装退出码、lockfile 存在性 | 安装耗时 / 磁盘占用 |
| 测试文件数、用例数、通过率（迁移前 vs 迁移后） | — |
| typecheck 两包退出码 | — |
| 产物页数、文件数、逐页体积、资源前缀 | 逐字节 diff（基线产物按计划在 T6 删除，无法逐字节比对） |
| turbo 缓存命中 / 未命中行为 | 远程缓存（未启用） |
| 契约测试断言 | GitHub Actions 实际运行（本地无法执行 CI 运行时） |
