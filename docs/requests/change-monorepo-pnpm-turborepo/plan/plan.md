# Plan：pnpm + Turborepo 架构迁移

- 上游：`spec/spec.md`（framework-approved）、`design/architecture-design.md`
- product-content delta：全部任务为 **none**（本请求不产生产品可见内容）
- 串行执行：T1→T9 严格顺序；T7/T8 可在 T6 通过后并行准备，但合并前必须串行复核

---

## 0. 全局任务概览

| ID | 任务 | 依赖 | 验收映射 |
|----|------|------|---------|
| T1 | 建立 workspace 根配置骨架 | — | AC-1、AC-9 |
| T2 | 站点应用迁入 `apps/web` | T1 | AC-9、AC-10 |
| T3 | 抽出 `packages/content` 并重写包内 import | T2 | AC-10 |
| T4 | 改写 web 侧全部跨包引用 | T3 | AC-10 |
| T5 | 补齐各包 `package.json` / `tsconfig` / vitest 配置 | T1-T4 | AC-2、AC-3 |
| T6 | lockfile 切换与依赖安装 | T5 | AC-1、AC-4 |
| T7 | CI workflow 改写与部署契约测试适配 | T6 | AC-7 |
| T8 | README 实现文档同步 | T6 | AC-8 |
| T9 | 全量验证与清理复核 | T6-T8 | AC-1..AC-10 |

---

## T1 建立 workspace 根配置骨架

**目标**：根目录成为 pnpm workspace + turbo 编排入口。

**范围（新增）**：`pnpm-workspace.yaml`、`turbo.json`、`tsconfig.base.json`；根 `package.json` 重写。

**前置条件**：无。

**实现合同**

1. `pnpm-workspace.yaml`：
   ```yaml
   packages:
     - apps/*
     - packages/*
   onlyBuiltDependencies:
     - esbuild
   ```
2. `turbo.json`（spec 4.4 全量落地）：
   - `build`：`dependsOn ["^build"]`、`outputs ["dist/**"]`、`env ["BASE_PATH"]`、`inputs ["$TURBO_DEFAULT$","$TURBO_ROOT$/packages/content/src/**","$TURBO_ROOT$/_data/**"]`
   - `typecheck`：`dependsOn ["^typecheck"]`、`outputs []`、同 `inputs`
   - `test`：`dependsOn ["^build"]`、`outputs []`、同 `inputs`
   - `dev`：`cache false`、`persistent true`
   - `preview`：`cache false`、`persistent true`
3. `tsconfig.base.json`：`target ES2022`、`module ESNext`、`moduleResolution Bundler`、`strict true`、`skipLibCheck true`、`jsx preserve`（不含 `paths`、不含 `types`）。
4. 根 `package.json`：`name skill-hub`、`private true`、`version 0.1.0`、`type module`、`packageManager "pnpm@11.28.5"`、`engines.node ">=24.0.0"`、六个脚本按 spec 4.3、`devDependencies {"turbo":"^2.11.14"}`。
5. `.gitignore` 追加 `.turbo/`（保留原有 4 行）。

**禁止**：根 `package.json` 保留任何原应用依赖。

**风险**：turbo 版本与 pnpm 版本不匹配 → 安装后实跑 `pnpm build` 验证。

**验证**：文件存在；`node -e` / `pnpm pkg` 不报语法错；`.gitignore` 含 `.turbo/`。

```mermaid
flowchart LR
  A[开始] --> B[写 pnpm-workspace.yaml]
  B --> C[写 tsconfig.base.json]
  C --> D[写 turbo.json 任务图]
  D --> E[重写根 package.json]
  E --> F{JSON/YAML 可解析?}
  F -->|否| G[修正语法] --> F
  F -->|是| H[追加 .turbo 到 .gitignore]
  H --> I[成功出口]
```

---

## T2 站点应用迁入 `apps/web`

**目标**：站点运行面成为独立包目录。

**范围**：`git mv` 移动 `src`、`index.html`、`vite.config.ts`、`tsconfig.json`、`tsconfig.app.json` → `apps/web/`。

**前置条件**：T1 完成（`apps/` 可创建）。

**步骤**

1. `git mv src apps/web/src`
2. `git mv index.html apps/web/index.html`
3. `git mv vite.config.ts apps/web/vite.config.ts`
4. `git mv tsconfig.json apps/web/tsconfig.json`（原文件稍后由 T5 改写为 extends 形式）
5. `git mv tsconfig.app.json apps/web/tsconfig.app.json`
6. 删除根 `tsconfig.app.tsbuildinfo`（构建缓存残留）

**保留不动**：`_data/`、`.agents/`、`scripts/`、`docs/`、`PRD.md`、`LICENSE`、`.github/`。

**验收**：根目录不再有 `src/`、`index.html`、`vite.config.ts`、`tsconfig.app.json`。

```mermaid
flowchart LR
  A[开始] --> B[git mv src → apps/web/src]
  B --> C[git mv index.html / vite.config.ts / tsconfig*.json]
  C --> D[删除 tsconfig.app.tsbuildinfo]
  D --> E{根目录残留?}
  E -->|有| F[补 git mv] --> E
  E -->|无| G[成功出口]
```

---

## T3 抽出 `packages/content` 并重写包内 import

**目标**：内容领域层成为可被 web 依赖的独立包。

**范围**：移动 6 个文件 + 2 个测试同行，新建 `src/index.ts`。

**步骤**

1. 建立 `packages/content/src/{adapters,config,skills,types}`。
2. `git mv`：
   - `apps/web/src/content/adapters/skill-adapter.ts` → `packages/content/src/adapters/`
   - `apps/web/src/content/adapters/skill-adapter.test.ts` → 同上
   - `apps/web/src/content/config/site-config.ts`（+test）→ `packages/content/src/config/`
   - `apps/web/src/content/skills/load-skill-records.ts`（+test）→ `packages/content/src/skills/`
   - `apps/web/src/types/content.ts` → `packages/content/src/types/content.ts`
   - `apps/web/src/types/skill.ts` → `packages/content/src/types/skill.ts`
3. 删除空的 `apps/web/src/content/`。
4. 重写包内 import 为相对路径：
   - `skill-adapter.ts`：`@/types/content` → `../types/content`；`@/types/skill` → `../types/skill`（均为 type-only）
   - `site-config.ts`：同上两条；`'../../../_data/config.yaml?raw'` → `'../../../../_data/config.yaml?raw'`
   - `load-skill-records.ts`：`@/types/content` → `../types/content`；glob `'../../../_data/real-skills/**/SKILL.yaml'` → `'../../../../_data/real-skills/**/SKILL.yaml'`
   - 三个测试：`@/content/adapters/skill-adapter` → `../adapters/skill-adapter`；`@/content/config/site-config` → `../config/site-config`；`@/content/skills/load-skill-records` → `./load-skill-records`；`@/types/content` → `../types/content`
   - `load-skill-records.test.ts` 的 glob 同步改成 `../../../../_data/...`，并把 key 断言前缀改为 `../../../../_data/real-skills/`
5. 新建 `packages/content/src/index.ts`，按 spec 4.5 逐个显式 `export type` / `export`。

**禁止**：用 `export *`；在包内保留 `@/` 别名；为内容层新增任何函数。

**验收**：包内 0 个 `@/` 命中；`index.ts` 导出清单与 spec 4.5 逐项一致。

```mermaid
flowchart LR
  A[开始] --> B[git mv 6 文件 + 3 测试]
  B --> C[相对路径改写]
  C --> D[_data 相对层级 3→4 级]
  D --> E[新建 index.ts 显式导出口]
  E --> F{包内仍有 @/ ?}
  F -->|有| C
  F -->|无| G[成功出口]
```

---

## T4 改写 web 侧全部跨包引用

**目标**：web 只通过包名消费内容层。

**范围（仅改 import 行）**

| 文件 | 改动 |
|------|------|
| `views/HomeView.vue` | `@/content/config/site-config` → `@skill-hub/content` |
| `views/SkillsView.vue` | 同上；`@/types/skill` → `@skill-hub/content` |
| `views/SkillDetailView.vue` | 同上（`@/utils/markdown/render-markdown` 保持） |
| `components/common/AppHeader.vue` | `@/content/config/site-config` → `@skill-hub/content` |
| `router/index.ts` | `@/content/skills/load-skill-records` → `@skill-hub/content` |
| `router/index.test.ts` | 同上（`@/` 其余保持） |
| `features/skills/queries/skill-queries.ts` | `@/content/skills/load-skill-records`、`@/content/adapters/skill-adapter`、`@/types/content`、`@/types/skill` → 合并为一条 `@skill-hub/content` 导入 |
| `features/skills/queries/skill-queries.test.ts` | `@/types/content`、`@/types/skill` → `@skill-hub/content` |
| `features/skills/components/SkillCard.vue` | `@/types/skill` → `@skill-hub/content` |
| `features/skills/components/SkillRelatedList.vue` | 同上 |
| `features/skills/components/SkillDetailMeta.vue` | 同上 |

**禁止**：改动这些文件的任何非 import 行；合并同源 import 时改变导入符号。

**验收**：全仓 `@/content`、`@/types/content`、`@/types/skill` 命中数为 0。

```mermaid
flowchart LR
  A[开始] --> B[按表逐文件替换 import]
  B --> C[合并同文件多源导入]
  C --> D[全仓搜索 @/content 与 @/types]
  D --> E{命中 0?}
  E -->|否| B
  E -->|是| F[成功出口]
```

---

## T5 补齐包配置

**目标**：两个包具备可独立运行的脚本、tsconfig 与测试配置。

**范围**

1. `apps/web/package.json`（新建）：`@skill-hub/web`，deps 为原 9 项去掉 `yaml` 并加 `"@skill-hub/content": "workspace:*"`；devDeps 原 11 项不变；六个脚本按 spec 4.3。
2. `apps/web/tsconfig.json` 改写为 `extends "../../tsconfig.base.json"` + `baseUrl "."` + `paths {"@/*": ["src/*"]}` + `types ["vite/client"]` + 原 include。
3. `apps/web/tsconfig.app.json` 改写为 `extends "./tsconfig.json"` + `composite true` + `lib` + `types ["vite/client","node"]` + `include ["src/**/*","vite.config.ts"]`。
4. `packages/content/package.json`（新建）：`@skill-hub/content`、`private`、`type module`、`exports` 三条件、`scripts {typecheck,test}`、`dependencies {yaml}`、`devDependencies {typescript,vite,vitest}`。
5. `packages/content/tsconfig.json`：`extends "../../tsconfig.base.json"` + `types ["vite/client"]` + `include ["src/**/*.ts"]`。
6. `packages/content/vitest.config.ts`：`test.environment "node"`、`test.include ["src/**/*.test.ts"]`。

**风险**：`exports` 指向 `.ts` 在 `vue-tsc` 下解析失败 → 由 T9 的 typecheck 暴露；若失败，改在 `exports` 增加 `types` 条件（spec 4.5 已给出形态）。

**验收**：`pnpm --filter @skill-hub/web typecheck`、`pnpm --filter @skill-hub/content typecheck` 各自可运行（此时可能因未安装依赖而报缺失，属 T6 前置）。

```mermaid
flowchart LR
  A[开始] --> B[写 apps/web/package.json]
  B --> C[改 web tsconfig 两级 extends]
  C --> D[写 content package.json + tsconfig]
  D --> E[写 content vitest.config.ts]
  E --> F{配置可解析?}
  F -->|否| G[修正] --> F
  F -->|是| H[成功出口]
```

---

## T6 lockfile 切换与依赖安装

**目标**：pnpm 成为唯一包管理器。

**步骤**

1. 删除 `package-lock.json`。
2. 删除根 `node_modules/`（npm 扁平布局与 pnpm 符号链接布局不兼容）。
3. 删除根 `dist/`（旧产物，避免与 `apps/web/dist` 混淆）。
4. 仓库根执行 `pnpm install`。
5. 若报 `Ignored build scripts` 且导致 vite 不可用，确认 `onlyBuiltDependencies: [esbuild]` 生效后重跑。

**验收**：`pnpm-lock.yaml` 存在；`package-lock.json` 不存在；`node_modules/@skill-hub` 下出现两个 workspace 链接。

```mermaid
flowchart LR
  A[开始] --> B[删 package-lock.json / node_modules / dist]
  B --> C[pnpm install]
  C --> D{退出码 0?}
  D -->|否| E[看错误：engines / build scripts / registry]
  E --> F[按 clarifications Q5 或 onlyBuiltDependencies 修正] --> C
  D -->|是| G{workspace 链接就位?}
  G -->|否| C
  G -->|是| H[成功出口]
```

---

## T7 CI workflow 改写与契约测试适配

**目标**：CI 与产物路径契约与新架构一致。

**范围**

1. `.github/workflows/deploy.yml`：
   - 在 setup-node 之前插入 `pnpm/action-setup@v4`，`version: 11.28.5`
   - setup-node 保留 `node-version: 24`，`cache: pnpm`
   - `npm ci` → `pnpm install --frozen-lockfile`
   - `npm run build` → `pnpm build`
   - `path: ./dist` → `path: ./apps/web/dist`
   - 保留 permissions / concurrency / 其余 action 版本
2. `apps/web/src/test/static-delivery-workflow.test.ts`：
   - workflow 路径改为基于文件自身位置解析（`fileURLToPath(new URL('../../../.github/workflows/deploy.yml', import.meta.url))`）
   - 断言改为 spec 5.6 的 7 条：包含 `pnpm/action-setup`、`version: 11.28.5`、`cache: pnpm`、`pnpm install --frozen-lockfile`、`pnpm build`、`path: ./apps/web/dist`、`contents: read` / `pages: write` / `id-token: write`、`upload-pages-artifact@v3`、`deploy-pages@v4`、`environment:` / `name: github-pages`
   - 断言不含 `npm ci`、`peaceiris/actions-gh-pages`、`publish_branch`

**禁止**：把测试引用当作保留旧 workflow 的依据。

**验收**：`pnpm --filter @skill-hub/web test` 中该测试通过。

```mermaid
flowchart LR
  A[开始] --> B[改 deploy.yml 四段]
  B --> C[改测试路径解析]
  C --> D[改断言为新契约]
  D --> E{测试通过?}
  E -->|否| F{是断言旧契约还是真失败?}
  F -->|旧契约| D
  F -->|真失败| B
  E -->|是| G[成功出口]
```

---

## T8 README 文档同步

**目标**：实现文档与真实命令一致。

**范围**：`README.md` 四节重写。

1. Local Development：`pnpm install` / `pnpm dev`
2. Verification：`pnpm test` / `pnpm typecheck` / `pnpm build` / `BASE_PATH=/skill-hub/ pnpm build`
3. 新增「仓库结构」小节：`apps/web`、`packages/content`、`_data`、`.agents`、根配置
4. GitHub Pages Deployment：`pnpm/action-setup` + `pnpm install --frozen-lockfile` + `pnpm build` + 产物 `apps/web/dist`
5. 「Content Maintenance」小节路径保持不变（`_data/config.yaml`、`_data/skills/*.yaml`）

**验收**：README 无 `npm ci` / `npm run` 字样；所有命令与实际脚本一一对应。

```mermaid
flowchart LR
  A[开始] --> B[改 Local Development]
  B --> C[改 Verification]
  C --> D[加仓库结构小节]
  D --> E[改 Deployment]
  E --> F{命令与脚本一致?}
  F -->|否| B
  F -->|是| G[成功出口]
```

---

## T9 全量验证与清理复核

**目标**：AC-1..AC-10 全部有证据。

**步骤（顺序固定）**

1. `pnpm install`（幂等复跑）
2. `pnpm typecheck`
3. `pnpm test`
4. `pnpm build` → 记录 `apps/web/dist` 产物清单与页数基线
5. `BASE_PATH=/skill-hub/ pnpm build` → 检查 `index.html` 资源前缀
6. 产物内容检查：技能记录数 5、`agent-frontend-agent-framework` 存在
7. 全仓搜索残留：`@/content`、`@/types/content`、`@/types/skill`、`npm ci`、`package-lock`
8. 目录复核：根无 `src/`、`dist/`、`vite.config.ts`、`tsconfig.app.json`、`tsconfig.app.tsbuildinfo`
9. `git status` 复核 diff 范围仅限 spec 第 11 节允许清单

**失败处理**：按 self-healing 闭环回流到 T1-T8 对应任务；同一阻塞连续 3 次未解 → 记录 `loop.state=blocked`。

```mermaid
flowchart LR
  A[开始] --> B[install]
  B --> C[typecheck]
  C --> D[test]
  D --> E[build + 产物基线]
  E --> F[BASE_PATH build]
  F --> G[残留扫描 + 目录复核]
  G --> H{全部 AC 通过?}
  H -->|否| I[分类缺陷 → 回流 T1-T8]
  I --> B
  H -->|是| J[写 verification.md / review.md]
```

---

## 验证策略

| 层 | 命令 | 覆盖 |
|----|------|------|
| 依赖层 | `pnpm install` | lockfile、workspace 链接、build script 放行 |
| 类型层 | `pnpm typecheck`（两包） | 跨包 `exports` 解析、`@/` 别名、声明来源 |
| 行为层 | `pnpm test`（7 文件） | 内容层归一、分类、glob 契约、路由、store、部署契约 |
| 构建层 | `pnpm build` ×2 base | SSG 产物、子路径前缀、缓存键 |
| 内容层 | 产物 + 测试 | 记录数、ID 存在性、分类对齐 |
| 文档层 | 人工对照 | README ↔ 脚本 |

## 回滚说明

任一验收失败且无法在自愈闭环内修复时：`git reset --hard HEAD` + `git clean -fd`（注意保留 `_data/` 内容），恢复单包 npm 布局。因迁移为纯文件移动与配置重写，回滚无数据损失。

## Self-healing 闭环

`execute → verify → review → （缺陷分类）→ owning stage → execute`，上限 7 次迭代；同一阻塞 3 次未解则标记 blocked 并记录解阻条件。缺陷分类映射：命令行 / 路径 / 配置错误 → T1-T6；契约与测试不符 → T7；文档不符 → T8。
