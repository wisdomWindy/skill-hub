# Source Snapshot：pnpm + Turborepo 架构迁移

本请求为 direct-change，无 PRD。本文件是下游唯一可消费的来源快照。

## 一、Verbatim Source Evidence Index

| ID | 来源 | 原文（逐字） |
|----|------|-------------|
| SRC-1 | 用户指令 | 「把当前项目改成pnpm+Turborepo架构」 |
| SRC-2 | 用户选项回答（布局） | 「apps/web + 根级公共配置（推荐）」 |
| SRC-2-说明 | 该选项描述 | 「把现有 Vue 站点整体搬到 apps/web/，根目录只留 pnpm workspace、turbo.json、tsconfig.base.json 等公共配置。标准 Turborepo 结构，后续加包零成本。」 |
| SRC-3 | 用户选项回答（内容层） | 「抽成 packages/content」 |
| SRC-3-说明 | 该选项描述 | 「真正体现 turbo 任务依赖（content build → web build），但要重写 import 路径与 tsconfig 引用，回归风险更高。」 |

## 二、closed-world product scope allowlist

本请求不产生任何新的用户可见产品内容。allowlist 仅包含构建与仓库结构变更：

| Item | 授权来源 |
|------|---------|
| 使用 pnpm 作为包管理器 | SRC-1（「pnpm」） |
| 引入 Turborepo | SRC-1（「Turborepo」） |
| 站点迁入 `apps/web/` | SRC-2 |
| 根目录仅保留公共配置 | SRC-2 |
| 内容层抽成 `packages/content` | SRC-3 |
| 重写 import 路径与 tsconfig 引用 | SRC-3（选项描述已明示该项存在） |

**产品可见内容 delta：none。** 站点渲染结果（页面、技能记录数、文案、分类、安装命令）必须与迁移前完全一致。

## 三、已确认事实（source-backed）

- 当前是单包项目：根 `package.json` name=`skill-hub`，`type=module`，engines `node: 24.x`。
- 当前脚本：`dev`(vite)、`build`(vite-ssg build src/app/main.ts)、`preview`、`typecheck`(vue-tsc -p tsconfig.app.json)、`test`(vitest run)、`test:watch`。
- 当前依赖锁定文件为 `package-lock.json`（npm）。
- 站点入口：`index.html` → `/src/app/main.ts`。
- 内容层现有 3 个生产模块 + 3 个测试：`content/adapters/skill-adapter.ts`、`content/config/site-config.ts`、`content/skills/load-skill-records.ts`。
- 内容层读取两处数据：`_data/config.yaml?raw` 与 `import.meta.glob('../../../_data/real-skills/**/SKILL.yaml')`。
- `src/types/content.ts` 为原始 YAML 记录类型，`src/types/skill.ts` 为视图模型类型；两者被内容层与 `src/features`、`src/views`、`src/components` 共同引用。
- `.github/workflows/deploy.yml`：`npm ci` + `npm run build` + 上传 `./dist`。
- `src/test/static-delivery-workflow.test.ts` 断言 workflow 含 `npm ci`、`path: ./dist`。
- `scripts/generate-real-skill-data.mjs`：读 `.agents/skills/**/SKILL.md`，写 `_data/real-skills/**/SKILL.yaml`。
- 迁移前测试基线：7 个测试文件（`skill-adapter.test.ts`、`site-config.test.ts`、`load-skill-records.test.ts`、`skill-queries.test.ts`、`router/index.test.ts`、`stores/theme.test.ts`、`test/static-delivery-workflow.test.ts`）。

## 四、已确认决策（confirmed decisions）

| ID | 决策 | 来源 |
|----|------|------|
| CD-1 | 采用 `apps/*` + `packages/*` workspace 布局 | SRC-2 |
| CD-2 | 内容层成为独立包 `@skill-hub/content` | SRC-3 |
| CD-3 | 迁移必须保持站点渲染结果等价 | 需求隐含（迁移而非改功能）+ 框架 source-grounding |
| CD-4 | 部署仍走 GitHub Pages，产物路径随应用移动更新 | 代码事实 + CD-1 的必要闭包 |

## 五、source-derived 后果（允许，但只作为必要闭包）

以下内容不是新产品内容，而是 CD-1/CD-2 的直接机械后果，必须在本次闭包内完成：

| ID | 后果 | 推导 |
|----|------|------|
| SD-1 | 新建 `pnpm-workspace.yaml`、`turbo.json`、`tsconfig.base.json` | SRC-1 + SRC-2 |
| SD-2 | `package-lock.json` 删除，生成 `pnpm-lock.yaml` | SRC-1 |
| SD-3 | 全量改写 `@/content/*`、`@/types/*` 引用为包导入 | CD-2 |
| SD-4 | 部署 workflow 安装步骤改 pnpm，构建改根 turbo，产物路径改 `apps/web/dist` | CD-1 + CD-4 |
| SD-5 | `static-delivery-workflow.test.ts` 断言随新 workflow 适配 | 既有测试是适配面，不是保留旧实现的理由 |
| SD-6 | `README.md` 安装 / 验证 / 部署命令更新 | doc-implementation parity |
| SD-7 | `README.md` 的「本地开发 / 验证」命令由 npm 改为 pnpm + turbo | SRC-1 + SD-6 |
| SD-8 | `.gitignore` 增加 turbo 缓存目录 | SRC-1 |

### SD 决策说明：`_data/` 保持仓库根目录（不迁入包内）

初版曾计划把 `_data/` 迁入 `packages/content/data/`（让 turbo 默认缓存键自动覆盖数据）。经核对来源后改为**保留在仓库根**，原因：

- `PRD.md` 第 214/279/448/489/502/516 行与 `README.md` 第 27-29 行都以 `_data/config.yaml`、`_data/skills/*.yaml` 作为内容数据位置记录；迁走会让两份文档的路径失真，属于无收益的文档破坏。
- `_data/real-skills` 的上游是仓库根 `.agents/skills`（`scripts/generate-real-skill-data.mjs` 负责生成），两者本就成对位于仓库根，保持同级更符合其真实 owner。
- turbo 缓存正确性用显式 `inputs`（`$TURBO_ROOT$/_data/**`）解决，代价是一个配置项，换取文档与既有目录语义不变（见 `spec/spec.md` 第 6.4 节）。

因此 `scripts/generate-real-skill-data.mjs` 的读写路径**保持不变**。

## 六、技术选择（可逆、非用户可见，记录而非请示）

| ID | 选择 | 理由 |
|----|------|------|
| TA-1 | `packages/content` 以 TS 源码形式被消费（`exports` 指向 `src/index.ts`，不预编译 dist） | 与 Vite/vitest 同构，避免双构建与 sourcemap 断链；`?raw` 与 `import.meta.glob` 必须在最终 bundler 内解析 |
| TA-2 | `engines.node` 放宽为 `>=24`，`.nvmrc`/`.node-version` 仍为 `24`，CI 仍固定 24 | 当前开发机 Node 为 26，`24.x` 会在每条 pnpm 命令产生 engine 警告；下限仍为 24，与 Vite 7 要求兼容 |
| TA-3 | 内容包测试使用 `node` 环境；web 测试保留 `jsdom` | 内容包为纯函数，无 DOM 依赖 |
| TA-4 | `turbo build` 任务声明 `env: ["BASE_PATH"]` | 该环境变量改变产物 base 路径，必须进入缓存键 |

## 七、missing-source

无。本请求无产品可见内容新增，故不存在需要回退确认的产品语义缺口。

## 八、out of scope

见 `request.md` 第八节。额外记录：不引入 CI 的 `turbo --filter` 增量部署、不引入 changesets、不拆分 `src/features`、不新增 workspace 包。
