# Architecture Design：pnpm + Turborepo 架构迁移

- 上游输入：`spec/spec.md`（framework-approved）、`spec/clarifications.md`、`artifacts/prd-snapshot.md`
- 本文件只决定结构与依赖，不改写 spec 的行为、范围、验收标准、公开 API 名单或数据路径。

---

## 1. 业务能力边界与 ownership map

| 能力 | owner | 说明 |
|------|-------|------|
| 站点渲染（路由、页面、组件、store、markdown 渲染） | `apps/web` | 唯一可运行前端面 |
| 内容领域模型与读取（YAML 记录 → 视图模型） | `packages/content` | 纯函数 + 构建期静态导入，无运行时 IO |
| 内容数据源（`_data/**`） | 仓库根（repo-level asset） | 由 `scripts/generate-real-skill-data.mjs` 从 `.agents/skills` 生成 |
| 构建编排 | 根（`turbo.json`） | 不拥有业务逻辑，只声明任务图与缓存键 |
| 部署 | `.github/workflows/deploy.yml` | 拥有产物路径与 Pages 发布 |

**writable state owner**：本迁移不引入任何新状态。`apps/web/src/stores/theme.ts` 仍是唯一 writable store；content 包无状态（纯函数）。**derived state** 仍由 `src/features/skills/queries/skill-queries.ts` 在 web 内派生。DTO 语义归一仍留在 `packages/content/src/adapters/skill-adapter.ts`，不进入 template / computed / watch。

---

## 2. 文件结构（目标）

```
skill-hub/
├── package.json                # root @skill-hub/root (private)
├── pnpm-workspace.yaml
├── pnpm-lock.yaml
├── turbo.json
├── tsconfig.base.json
├── .gitignore
├── README.md
├── _data/                      # 不动
├── .agents/                    # 不动
├── scripts/                    # 不动
├── docs/requests/              # 本次工件
├── apps/web/
│   ├── index.html
│   ├── package.json
│   ├── tsconfig.json
│   ├── tsconfig.app.json
│   ├── vite.config.ts
│   └── src/
│       ├── App.vue
│       ├── env.d.ts
│       ├── app/main.ts
│       ├── assets/styles/main.css
│       ├── components/common/{AppFooter,AppHeader,ThemeToggle}.vue
│       ├── features/skills/{components,queries}
│       ├── layouts/PublicLayout.vue
│       ├── router/index.ts (+index.test.ts)
│       ├── stores/theme.ts (+theme.test.ts)
│       ├── test/setup.ts, test/static-delivery-workflow.test.ts
│       ├── types/vendor.d.ts
│       ├── utils/markdown/render-markdown.ts
│       └── views/{HomeView,SkillsView,SkillDetailView}.vue
└── packages/content/
    ├── package.json
    ├── tsconfig.json
    ├── vitest.config.ts
    └── src/
        ├── index.ts
        ├── adapters/skill-adapter.ts (+skill-adapter.test.ts)
        ├── config/site-config.ts (+site-config.test.ts)
        ├── skills/load-skill-records.ts (+load-skill-records.test.ts)
        └── types/content.ts, types/skill.ts
```

被删除的根级文件：`src/`、`index.html`、`vite.config.ts`、`tsconfig.json`、`tsconfig.app.json`、`package-lock.json`、`tsconfig.app.tsbuildinfo`。

---

## 3. 依赖方向矩阵

| from | to | 允许 | 说明 |
|------|----|------|------|
| `apps/web` | `@skill-hub/content` | ✅ | 唯一跨包生产依赖 |
| `apps/web` | `_data/**` | ❌ | web 不得直接读内容数据，必须经 content 包 |
| `packages/content` | `apps/web` | ❌ | 禁止反向依赖；content 不 import 任何 UI / 路由 / store |
| `packages/content` | `_data/**` | ✅ | 构建期静态导入（`?raw` / glob），唯一数据读取点 |
| `packages/content` | `@/` 别名 | ❌ | 该别名属于 web，包内只用相对路径 |
| 根 | 任一台任意包源码 | ❌ | 根只有配置，无源码 import |
| 任一台任意包 | 根 `turbo` 运行时 | ❌ | turbo 只在命令层存在，不进 bundle |

**循环风险**：无。图为单向 `web → content → _data`。

---

## 4. 数据生命周期

```
.agents/skills/**/SKILL.md        (repo root, 维护者写入)
        │ scripts/generate-real-skill-data.mjs（仓库根，本次不变）
        ▼
_data/real-skills/**/SKILL.yaml   (repo root, 构建期输入)
        │ import.meta.glob(..., {eager:true, query:'?raw'})  ← packages/content
        ▼
SkillRecord (raw DTO)             ← packages/content/src/types/content.ts
        │ toSkillSummary / toSkillDetail（纯函数归一）
        ▼
SkillSummary / SkillDetail        ← packages/content/src/types/skill.ts
        │ 经 src/index.ts 公开导出
        ▼
apps/web: router / skill-queries / views / components（只读消费）
```

`_data/config.yaml` 走同构路径：`?raw` → `SiteConfigRecord` → `loadSiteConfig()` → `SiteConfig`。

**数据语义归一位置**：仍在 `packages/content/src/adapters/skill-adapter.ts`。web 侧不得为展示补兜底。

---

## 5. 架构决策记录（ADR）

### ADR-1：内部包以 TS 源码消费，不预构建

- **问题**：`@skill-hub/content` 是否需要 `dist` 构建产物？
- **选择**：`exports` 直接指向 `src/index.ts`；turbo 中无 `build` 任务。
- **备选**：`tsc -p tsconfig.build.json` 产出 `dist`，`exports` 指向 `dist`。
- **为何最小充分**：content 的入口同时依赖 Vite 专有语义（`?raw`、`import.meta.glob`），`tsc` 无法产出可用 ESM；预构建必然引入"tsc 产物 + bundler 二次处理"的双构建与 sourcemap 断链。源码消费让唯一 bundler（Vite/vitest）同时负责类型与变换。
- **代价**：turbo 无法用产物哈希推断下游新鲜度 → 必须用显式 `inputs`（见 ADR-2）。
- **依赖方向**：不变。
- **验证证据**：`pnpm build` 产物 + `pnpm test` 全绿。

### ADR-2：turbo 缓存键用显式 `inputs` 覆盖跨包输入

- **问题**：turbo 默认 `inputs` 只含本包目录，`apps/web` 的构建实际依赖 `packages/content/src/**` 与 `_data/**`。
- **选择**：`build` / `typecheck` / `test` 三个任务统一声明:
  `inputs: ["$TURBO_DEFAULT$", "$TURBO_ROOT$/packages/content/src/**", "$TURBO_ROOT$/_data/**"]`
- **备选**：让 content 拥有 build 任务以使用产物哈希（被 ADR-1 否定）；或在 web 包内复制数据（被 `PRD.md` FR4.1 否定）。
- **为何最小充分**：两个 glob 覆盖全部真实跨包输入，无新增结构。
- **扩展缝**：若未来新增包，`inputs` 需要同步扩展——记录为已知维护点，不预先泛化。

### ADR-3：`_data/` 留在仓库根

- **问题**：内容数据位于 web 与 content 之外。
- **选择**：保持仓库根，content 用 `../../../../_data/**` 读取。
- **备选**：迁入 `packages/content/data/`（缓存更自然）。
- **为何最小充分**：`PRD.md` FR4.1/FR4.2 与 `README.md` 都以根 `_data/` 为内容位置；上游 `.agents/skills` 也在根，二者成对。迁移收益仅是一个配置 glob，代价是两处文档失真与数据副本风险。
- **代价**：content 包非自足（已知，记录在 ADR 与 spec 风险表）。
- **回滚面**：`git mv _data packages/content/data` + 改两处相对路径 + 改 `inputs`，完全可逆。

### ADR-4：不加 path alias 跨包

- **选择**：跨包只用包名 `@skill-hub/content`；`@/` 仅留在 web 内部。
- **为何**：alias 会让依赖方向不可见，并模糊"包边界"这一本次唯一的结构增量。

### ADR-5：不做无效 "content 包内 dist + 复制数据" 结构

- **明确拒绝**：manager / factory / registry / plugin 化构建、`content` 导出 `getDataDir()` 之类抽象、为 turbo 图边伪造 `build` 任务。
- **理由**：无真实变化轴，属框架禁止的 speculative future-proofing。

---

## 6. 复用候选扫描与 Anti-DRY

| 候选 | 业务语义 | 分层 | 真实生产使用点 | 变化稳定性 | 变因数 | 决策 |
|------|---------|------|---------------|-----------|--------|------|
| `src/content/**` 三个模块 | 内容领域唯一读取层 | 领域层 | web 6 处消费 | 稳定 | 2（数据源、字段） | **抽取到独立包**（本迁移的全部内容），非"抽公共函数" |
| `src/types/content.ts` + `skill.ts` | DTO 与视图模型 | 领域层 | web 12 处 + content 3 处 | 稳定 | 2 | 随内容层进入 content 包并通过 `index.ts` 再导出 |
| `renderMarkdown`（`src/utils/markdown/`） | 展示层渲染 | UI/工具层 | 1（SkillDetailView） | 稳定 | 1 | **保持原地不动**：仅 1 个生产调用方，且非内容领域语义（依赖 markdown-it / sanitize-html 等 UI 依赖），不得为"看起来像内容层"而迁入包 |
| `src/features/skills/queries/skill-queries.ts` | 列表筛选排序分页 | 应用层 | 3 个 view | 稳定 | 3 | **保持原地不动**：本迁移不改业务逻辑，仅改 import 行 |

无重复语义逻辑需要新建公共 owner；不存在"必须由 architecture-design 决定的抽取"。

---

## 7. 包公开 API 与导出边界

- `packages/content/src/index.ts` 是唯一公开入口，逐个 `export type` / `export` 显式列举（不用 `export *`）。
  - 理由：显式列举让公开面可在代码里直接审阅，符合 spec 4.5 的封闭清单；`export *` 会让未来新增内部符号意外泄漏。
- 包内模块之间的相对引用（`./types/content`、`../types/skill`）保持私有，不经 `index.ts` 中转（避免自循环）。

---

## 8. 状态拓扑

| 状态 | owner | 生命周期 | 本次是否变化 |
|------|-------|---------|------------|
| 主题偏好 | `apps/web/src/stores/theme.ts` | 客户端持久化 | 否 |
| 列表查询参数 | `skills/views/SkillsView.vue` + router | 路由驱动 | 否 |
| 构建缓存 | turbo `.turbo/` | 一次构建 | 新增（不计入运行状态） |
| lockfile | pnpm | 依赖变更 | 新增（替代 `package-lock.json`） |

无异步状态、无并发、无取消 / stale response 语义受影响。

---

## 9. 复杂度预算

| 预算项 | 上限 | 实际 |
|--------|------|------|
| 新增包 | 1 | `packages/content` |
| 新增根配置 | 4 | `pnpm-workspace.yaml`、`turbo.json`、`tsconfig.base.json`、`pnpm-lock.yaml` |
| 新增包内文件 | 10 | `package.json`、`tsconfig.json`、`vitest.config.ts`、`src/index.ts` + 6 个迁移文件 |
| 新增公开 API | 0 | 全部沿用迁移前符号 |
| 新增间接层级 | 0（构建层除外） | 运行时调用链不变 |
| 允许改动的业务代码 | 仅 import 行 | 见 spec 第 11 节 |

---

## 10. 迁移与清理设计

| 步骤 owner | 动作 | 清理触发 |
|-----------|------|---------|
| 文件移动 | `git mv` 保留历史：`src` → `apps/web/src`；`index.html`/`vite.config.ts`/`tsconfig*.json` → `apps/web/` | 移动完成即检查根目录无残留 |
| 内容层抽出 | `git mv` 6 个文件到 `packages/content/src/**` | 抽出后根 web 包不得再存在 `src/content`、`src/types/content.ts`、`src/types/skill.ts` |
| lockfile | 删除 `package-lock.json`，生成 `pnpm-lock.yaml` | 安装成功后确认旧文件不存在 |
| 构建残留 | 删除根 `dist/`、`tsconfig.app.tsbuildinfo`、npm 布局 `node_modules/` | pnpm 重装后确认 |
| import 改写 | 全库替换 `@/content/*`、`@/types/content`、`@/types/skill` → `@skill-hub/content` | 全库搜索确认 0 命中 |
| CI | 改写 `deploy.yml` 四段：setup / install / build / artifact | 契约测试通过 |
| 文档 | README 命令与目录结构同步 | AC-8 |

**rollback 面**：整个迁移是一次线性移动 + 配置重写，可用 `git reset --hard` 或反向 `git mv` 完整回滚；不存在数据迁移或不可逆副作用。

---

## 11. 架构风险与未决问题

| 风险 | 结构层原因 | 处置 |
|------|-----------|------|
| content 包不自足 | ADR-3 | 记录为显式取舍；未来若内容数据增长或需外部消费，再评估迁移 |
| `inputs` 需随新包维护 | ADR-2 | 记录维护点，不加抽象 |
| `exports` → `.ts` 依赖工具链支持 | ADR-1 | 由 `pnpm typecheck` + `pnpm build` + `pnpm test` 三重验证 |
| web 测试 cwd 变为 `apps/web` | 包内测试读取仓库根 workflow | 测试文件按自身位置解析路径（spec 5.7） |

未决问题：无。
