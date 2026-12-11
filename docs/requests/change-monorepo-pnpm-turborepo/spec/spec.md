# Spec：pnpm + Turborepo 架构迁移

- 请求：`change-monorepo-pnpm-turborepo`
- speed_profile：S3 broad
- 交付单元：请求级（非拆分）
- 本 spec 是 `plan` / `execute` / `verify` / `review` 的唯一行为合同

---

## 1. 目标与范围

### 1.1 目标

把单包 npm 项目改造为 pnpm workspace + Turborepo monorepo，站点应用迁入 `apps/web`，内容层抽为 `packages/content`，构建 / 测试 / 类型检查 / 部署命令全部由根级 turbo 统一编排。

### 1.2 范围内

| ID | 内容 |
|----|------|
| IN-1 | 根级 workspace 配置：`pnpm-workspace.yaml`、`turbo.json`、`tsconfig.base.json`、根 `package.json` 改写 |
| IN-2 | 站点应用迁入 `apps/web`（`index.html`、`src/**`、`vite.config.ts`、`tsconfig*.json`） |
| IN-3 | `src/content/**` + `src/types/content.ts` + `src/types/skill.ts` 抽为 `packages/content`（`@skill-hub/content`） |
| IN-4 | 全量 import 改写（`@/content/*`、`@/types/*` → `@skill-hub/content`；包内改相对路径） |
| IN-5 | 包管理器切换：`package-lock.json` → `pnpm-lock.yaml` |
| IN-6 | 各包 `package.json` / `tsconfig` / 测试配置 |
| IN-7 | `.github/workflows/deploy.yml` 改 pnpm + turbo，产物 `apps/web/dist` |
| IN-8 | 部署契约测试 `static-delivery-workflow.test.ts` 适配 |
| IN-9 | `README.md` 实现文档同步 |
| IN-10 | `.gitignore` 补充 turbo 缓存目录 |

### 1.3 范围外

不改页面布局 / 样式 / 文案 / 交互；不改技能数据与记录数；不改路由与 store 行为；不升级 Vue / Vite / Tailwind / TypeScript 主版本；不重构 `src/features`、`src/views`、`src/utils` 业务逻辑；不新增 workspace 包；不引入 changesets 或 `--filter` 增量部署；不修改 `PRD.md`（见 `spec/clarifications.md` Q3）。

---

## 2. Source grounding mapping

| 合同项 | 来源标签 | 引用 |
|--------|---------|------|
| 使用 pnpm | source-backed | SRC-1；`PRD.md` §10.2「包管理器 pnpm ≥ 8.0」 |
| 引入 Turborepo | source-backed | SRC-1 |
| `apps/web` + 根级公共配置 | confirmed-decision | SRC-2 |
| `packages/content` 抽包 | confirmed-decision | SRC-3 |
| import / tsconfig 引用改写 | confirmed-decision | SRC-3-说明 |
| 站点渲染结果等价 | source-derived | CD-3（迁移非改功能） |
| 部署走 GitHub Pages | code-fact | `.github/workflows/deploy.yml` |
| `_data/` 留在仓库根 | source-backed | `PRD.md` FR4.1 / FR4.2；`README.md` 27-29 行 |
| 测试 / typecheck / build 命令语义 | code-fact | 根 `package.json` scripts |
| 产物路径 `apps/web/dist` | source-derived | CD-1 + 现有 `path: ./dist` |

**产品可见内容 delta：none。** 本 spec 不新增任何字段、文案、控件、交互、状态、校验、路由或 API 语义。

---

## 3. User intent contract

| 项 | 内容 |
|----|------|
| literal request | 把当前项目改成 pnpm + Turborepo 架构 |
| practical goal | 仓库变成可增量扩展的 pnpm workspace monorepo，构建 / 测试 / 类型检查由 turbo 统一调度，且站点行为与部署结果不变 |
| success criteria | 见 `request.md` D1-D8 |
| forbidden interpretations | ① 只加 `turbo.json` 而不真正拆包（假 monorepo）；② 借迁移顺手重写业务代码或改功能；③ 只改本地脚本而让 CI 仍跑 `npm ci`；④ 把站点产物路径留空导致 Pages 发布 404；⑤ 为了 monorepo 而复制一份内容数据到包内 |
| acceptable approaches | 源码消费型内部包（不预编译 dist）；根级 turbo 聚合；显式 `inputs` 保证缓存正确 |
| verification checks | 安装 / 测试 / typecheck / 两种 base 构建 / 产物文件比对 / workflow 契约测试 / 文档对照 |

---

## 4. 目标结构合同

### 4.1 目录树（迁移后）

```
skill-hub/
├── .github/workflows/deploy.yml
├── .agents/                     # 不变：repo 级 skill 源
├── _data/                       # 不变：repo 级内容数据（config.yaml、skills/、real-skills/）
├── docs/                        # 不变：请求工件
├── scripts/generate-real-skill-data.mjs   # 不变
├── apps/
│   └── web/
│       ├── index.html
│       ├── package.json         # @skill-hub/web
│       ├── tsconfig.json
│       ├── tsconfig.app.json
│       ├── vite.config.ts
│       └── src/                 # 原 src/ 去掉 content 与 types/content、types/skill
├── packages/
│   └── content/
│       ├── package.json         # @skill-hub/content
│       ├── tsconfig.json
│       ├── vitest.config.ts
│       └── src/
│           ├── index.ts
│           ├── adapters/skill-adapter.ts(+.test.ts)
│           ├── config/site-config.ts(+.test.ts)
│           ├── skills/load-skill-records.ts(+.test.ts)
│           └── types/content.ts, types/skill.ts
├── package.json                 # 根：private，devDeps 仅 turbo
├── pnpm-workspace.yaml
├── pnpm-lock.yaml
├── tsconfig.base.json
└── turbo.json
```

### 4.2 包合同

| 包 | name | 私有 | 运行时依赖 | 开发依赖 |
|----|------|------|-----------|---------|
| 根 | `skill-hub` | 是 | 无 | `turbo` |
| `apps/web` | `@skill-hub/web` | 是 | 原 9 项依赖中移除 `yaml`，新增 `@skill-hub/content: workspace:*` | 原 11 项 devDeps 不变 |
| `packages/content` | `@skill-hub/content` | 是 | `yaml` | `typescript`、`vite`（仅为 `vite/client` 类型）、`vitest` |

### 4.3 脚本合同

| 位置 | 脚本 | 命令 |
|------|------|------|
| 根 | `dev` | `turbo run dev` |
| 根 | `build` | `turbo run build` |
| 根 | `preview` | `turbo run preview` |
| 根 | `typecheck` | `turbo run typecheck` |
| 根 | `test` | `turbo run test` |
| 根 | `test:watch` | `pnpm --filter @skill-hub/web test:watch` |
| web | `dev` / `build` / `preview` / `typecheck` / `test` / `test:watch` | 与迁移前同命令语义 |
| content | `typecheck` | `tsc --noEmit -p tsconfig.json` |
| content | `test` | `vitest run` |

### 4.4 turbo 任务图

| 任务 | dependsOn | outputs | cache | inputs |
|------|-----------|---------|-------|--------|
| `build` | `^build` | `dist/**` | 是 | 默认 + `$TURBO_ROOT$/packages/content/src/**` + `$TURBO_ROOT$/_data/**` |
| `typecheck` | `^typecheck` | `[]` | 是 | 同上 |
| `test` | `^build` | `[]` | 是 | 同上 |
| `dev` | — | — | 否，persistent | 不适用 |
| `preview` | — | — | 否，persistent | 不适用 |

`build` 任务额外声明 `env: ["BASE_PATH"]`（该变量改变产物 base 路径，必须进入缓存键）。

### 4.5 `@skill-hub/content` 公开 API

`package.json`:
```json
"exports": { ".": { "types": "./src/index.ts", "import": "./src/index.ts" } }
```

`src/index.ts` 必须且只能再导出：

- 类型：`SkillStatus`、`CategoryRecord`、`SiteConfigRecord`、`UsageExampleRecord`、`SkillRecord`、`SiteConfig`、`UsageExample`、`SkillSummary`、`SkillDetail`、`SkillSearchInput`、`SkillSortOption`、`PaginatedSkillResult`、`SkillAdapterContext`
- 函数：`loadSiteConfig`、`loadSkillRecords`、`toSkillSummary`、`toSkillDetail`

不得新增、改名的公开符号；不得再导出内部实现细节（如 `normalizeTags`）。

### 4.6 数据访问合同

| 读取 | 位置 | 迁移后路径（相对源文件） |
|------|------|------------------------|
| 站点配置 | `packages/content/src/config/site-config.ts` | `../../../../_data/config.yaml?raw` |
| 技能记录 | `packages/content/src/skills/load-skill-records.ts` | glob `../../../../_data/real-skills/**/SKILL.yaml` |
| 技能记录测试镜像 | `packages/content/src/skills/load-skill-records.test.ts` | 同上，且断言 key 前缀为 `../../../../_data/real-skills/` |

`_data/` 内容与 `scripts/generate-real-skill-data.mjs` 均不移动、不改写。

### 4.7 tsconfig 合同

| 文件 | 职责 |
|------|------|
| `tsconfig.base.json` | 共享 `compilerOptions`：`target ES2022`、`module ESNext`、`moduleResolution Bundler`、`strict`、`skipLibCheck`、`jsx preserve` |
| `apps/web/tsconfig.json` | `extends ../../tsconfig.base.json`；`baseUrl "."`、`paths {"@/*": ["src/*"]}`、`types ["vite/client"]`；include 同迁移前 |
| `apps/web/tsconfig.app.json` | `extends ./tsconfig.json`；`composite true`、`lib [ES2022,DOM,DOM.Iterable]`、`types [vite/client,node]`；include `src/**/*` + `vite.config.ts` |
| `packages/content/tsconfig.json` | `extends ../../tsconfig.base.json`；`types ["vite/client"]`；include `src/**/*.ts` |

包内源码禁止使用 `@/` 别名（该别名只属于 web）。

---

## 5. 行为合同（function-complete）

### 5.1 安装（D1）

1. 在仓库根执行 `pnpm install`。
2. 必须成功生成 `pnpm-lock.yaml`，并把两个 workspace 包链接进根 `node_modules`。
3. `package-lock.json` 必须不存在。
4. 若某个依赖的 build script 被 pnpm 拦截且导致 `vite` / `esbuild` 不可用，则必须在 `pnpm-workspace.yaml` 的 `onlyBuiltDependencies` 中放行该依赖，而不是改用 `--allow-all`。

### 5.2 测试（D2）

1. 根 `pnpm test` → turbo 依次执行 `@skill-hub/content#test` 与 `@skill-hub/web#test`。
2. 迁移前后测试文件数与用例数必须一致：7 个测试文件、全部用例通过。
3. content 包 3 个测试在 `node` 环境执行；web 包 4 个测试在 `jsdom` 环境执行。
4. 若某包失败，根命令以非 0 退出，且错误来自真实断言，不是路径 / 解析类配置错误。

### 5.3 类型检查（D3）

1. 根 `pnpm typecheck` 成功。
2. web 使用 `vue-tsc --noEmit -p tsconfig.app.json`；content 使用 `tsc --noEmit -p tsconfig.json`。
3. 跨包类型必须真实解析到 `packages/content/src/index.ts`，不允许用 `any` / `skipLibCheck` 之外的豁免绕过。

### 5.4 构建（D4/D6）

1. 根 `pnpm build` → turbo 执行 `@skill-hub/web#build`。
2. 产物目录为 `apps/web/dist`，必须包含 `index.html`。
3. 静态路由页数必须与迁移前一致（迁移前实际产物页数由执行阶段记录为基线）。
4. 技能记录数必须为 5，且 `agent-frontend-agent-framework` 存在、`agent-frontend-agent-framework-verify` 不存在（与既有内容测试一致）。

### 5.5 子路径构建（D5）

1. `BASE_PATH=/skill-hub/ pnpm build` 成功。
2. 产物 `index.html` 中的资源引用必须带 `/skill-hub/` 前缀。
3. 第二次构建不得复用第一次的 turbo 缓存（由 `env: ["BASE_PATH"]` 保证）。

### 5.6 部署契约（D7）

`deploy.yml` 必须满足：

1. 使用 `pnpm/action-setup`，且 `version` 与根 `package.json` 的 `packageManager` 一致。
2. `actions/setup-node` 的 `cache: pnpm` 且 `node-version: 24`。
3. 安装命令为 `pnpm install --frozen-lockfile`。
4. 构建命令为 `pnpm build`，并带 `BASE_PATH: /${{ github.event.repository.name }}/`。
5. 上传路径为 `./apps/web/dist`。
6. 保留 `contents: read` / `pages: write` / `id-token: write`、`upload-pages-artifact@v3`、`deploy-pages@v4`、`environment: github-pages`。
7. 不得出现 `npm ci`、`peaceiris/actions-gh-pages`、`publish_branch`。

### 5.7 部署契约测试（D7）

`apps/web/src/test/static-delivery-workflow.test.ts` 必须：

1. 以文件自身位置（而非 `process.cwd()`）解析 `.github/workflows/deploy.yml`，保证从 `apps/web` 作为 cwd 运行时同样可读。
2. 断言 5.6 的 1-7 项。

### 5.8 文档（D8）

`README.md` 必须覆盖：monorepo 目录结构、pnpm 安装与 dev、根级验证命令、内容维护路径（`_data/`，不变）、部署流程（pnpm + `apps/web/dist`）。README 不得出现与实际脚本不符的 `npm` 命令。

---

## 6. 边界与异常

| 场景 | 要求行为 |
|------|---------|
| 开发者直接执行 `npm install` | 不受支持；仓库不再提供 `package-lock.json`（README 只写 pnpm） |
| 单独运行某包脚本 | 允许 `pnpm --filter <pkg> <script>`；根脚本是主入口 |
| `_data` 变化但未重新构建 | turbo 必须视为缓存失效（由 `inputs` 保证） |
| `packages/content` 源码变化 | web 的 build / typecheck / test 缓存必须失效（由 `inputs` 保证） |
| `BASE_PATH` 变化 | build 缓存必须失效（由 `env` 保证） |
| content 包测试环境 | 必须为 `node`；若某测试需要 DOM，视为 spec 缺口并回退 |
| web 测试 cwd 为 `apps/web` | 所有跨包路径解析必须基于文件位置，不依赖 cwd |

---

## 7. 验收标准

| AC | 标准 | 验证方式 |
|----|------|---------|
| AC-1 | `pnpm install` 成功，`pnpm-lock.yaml` 存在，`package-lock.json` 不存在 | 命令 + 文件检查 |
| AC-2 | `pnpm test` 7 个测试文件全通过 | 命令输出 |
| AC-3 | `pnpm typecheck` 通过 | 命令输出 |
| AC-4 | `pnpm build` 产出 `apps/web/dist/index.html` | 命令 + 文件检查 |
| AC-5 | `BASE_PATH=/skill-hub/ pnpm build` 通过且产物带前缀 | 命令 + 产物检查 |
| AC-6 | 产物页数与技能记录数与迁移前一致 | 产物清单 + 内容测试 |
| AC-7 | workflow 满足 5.6 全部条款 | 契约测试 + 人工核对 |
| AC-8 | README 与实现一致 | 文档对照 |
| AC-9 | 根目录不再有 `src/`、`vite.config.ts`、`tsconfig.app.json`、`package-lock.json`；根 `node_modules` 不含 npm 布局残留 | 目录检查 |
| AC-10 | 全部包内 import 可解析，无 `@/content`、`@/types` 残留 | 全仓搜索 |

---

## 8. TypeScript context 合同

- 治理配置：`tsconfig.base.json` → `apps/web/tsconfig.json` → `apps/web/tsconfig.app.json`；`tsconfig.base.json` → `packages/content/tsconfig.json`。
- 影响实现的 compiler options：`paths`（仅 web 的 `@/*`）、`types`（web: `vite/client`+`node`；content: `vite/client`）、`moduleResolution: Bundler`（决定 `exports` 条件解析）。
- 必须读取的声明来源：`apps/web/src/env.d.ts`（`*.vue`、`*.yaml?raw`）、`apps/web/src/types/vendor.d.ts`（`markdown-it`、`sanitize-html`）、`vite/client`（`*?raw`）。
- 禁止：全仓 `.d.ts` 扫描；为通过类型检查而放宽 `strict` 或改用 `any`。

---

## 9. Pattern decision

| 项 | 结论 |
|----|------|
| 候选信号 | 构建编排（turbo 任务图）、跨包数据访问（`?raw` / `import.meta.glob`）、包导出边界 |
| 选择 | `reuse existing pattern` + `direct code`（Level 2 → Level 0） |
| 前端语法形态 | 纯配置（`package.json` / `turbo.json` / `tsconfig`）+ 一个显式 barrel（`src/index.ts`） |
| 拒绝项 | 不引入 adapter 层、factory、registry、plugin 机制；不为 content 造一个空 `build` 任务来伪造图边；不引入 path alias 到包内（会掩盖依赖方向） |
| 结论 | 迁移本身就是配置与边界重排，无新业务规则，不存在需要设计模式的变因轴 |

**locality decision**：`src/index.ts` 是必需的包入口（exports 边界），不是"单调用方 helper 抽文件"。其余无新增 helper / hook / mapper 文件。

---

## 10. Production code quality 约束

- 类型契约：`@skill-hub/content` 对外类型与迁移前逐字段等价（`SkillRecord` 的可空字段 `null | ''` 语义不得变化）。
- fail-fast：`loadSiteConfig` / `loadSkillRecords` 保持迁移前行为（解析失败即抛错），不新增兜底。
- 严格空值：`skill-adapter` 的 `normalizeUsageExamples` / `normalizeTags` 判空逻辑原样保留，不得改为 `??` 简化。
- 命名：不改任何现有函数名与类型名；新增文件仅 `index.ts`、`vitest.config.ts`。
- 性能：不为迁移引入 memoization / cache；turbo 缓存是构建层优化，不进入运行时代码。
- 边界状态：本迁移不涉及 UI 状态，`boundary UI states` 不适用。

---

## 11. Human review readiness 约束

- 允许改动：根构建配置、`apps/web/**` 路径移动、`packages/content/**` 新文件、`deploy.yml`、`README.md`、`.gitignore`、`docs/requests/**`。
- 禁止：任何 `src/features`、`src/views`、`src/components`、`src/stores`、`src/router`、`src/utils` 的内部逻辑修改（只允许改 import 行）。
- 禁止：宽泛格式化、顺手重命名、未批准的依赖版本调整。
- 必须：`git mv` 保留文件历史；每个 hunk 可映射到本 spec 的 IN 条目。
- 证据：安装、测试、typecheck、两种 base 构建、契约测试输出、产物清单。

---

## 12. Functional programming 约束

- 内容层 3 个模块保持纯函数（无 IO 副作用）；`?raw` / glob 是构建期静态导入，不产生运行时副作用。
- 不引入新的副作用边界；不改变 adapter 的"归一在适配层"现状。
- 不引入函数式工具库。

---

## 13. 架构路由信号（交给 architecture-design）

必须由 `architecture-design` 决定：包边界与 ownership、依赖方向矩阵、`_data` 跨包读取的归属、源码消费 vs 预构建的取舍、turbo `inputs` 覆盖面、迁移清理清单、复杂度预算。

不得由 `architecture-design` 改变：本 spec 的行为、范围、验收标准、公开 API 名单、数据路径。

---

## 14. 风险

| 风险 | 影响 | 缓解 |
|------|------|------|
| `exports` 指向 `.ts` 源码在 `vue-tsc` 下解析异常 | D3 失败 | 先跑 content typecheck；必要时为 exports 增加 `types` 条件（已写入 4.5） |
| pnpm 拦截 esbuild build script | D4 失败 | `onlyBuiltDependencies` 放行，并在验证阶段实跑 build |
| turbo 缓存跨包失效不全 | 产物陈旧 | 显式 `inputs` 覆盖 `packages/content/src/**` 与 `_data/**` |
| 相对路径层级从 3 级变 4 级 | 数据读不到 | 内容测试与构建双重验证 |
| CI 改动遗漏 | Pages 发布失败 | 契约测试 + workflow 逐条核对 |
| `_data` 位于包外 | content 包不自足 | 已在架构设计记录为显式取舍，并用 inputs 兜底 |

---

## 15. Self-healing completion bar

实现后必须闭环以下维度，缺一即回流：

- 需求一致性：`request.md` D1-D8 全部有证据。
- 业务逻辑：无产品可见 delta（产物对比验证）。
- 语法 / 类型：`pnpm typecheck` 通过。
- 运行时安全：构建产物可打开、资源路径正确。
- 代码组织：包边界与依赖方向符合 `architecture-design.md`。
- 可维护性：无 `@/content` 残留、无死配置、无重复数据副本。
- 技术债：无遗留 `package-lock.json`、无根级 `src/` 残留、无失效脚本。
