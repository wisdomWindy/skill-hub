# Execution Changelog：pnpm + Turborepo 架构迁移

- 请求：`change-monorepo-pnpm-turborepo`
- 上游：`spec/spec.md`（approved）、`design/architecture-design.md`、`plan/plan.md`（approved）

---

## 1. 变更总览

| 任务 | 状态 | 结果 |
|------|------|------|
| T1 根配置骨架 | done | 新增 `pnpm-workspace.yaml`、`turbo.json`、`tsconfig.base.json`；重写根 `package.json`；`.gitignore` 增 `.turbo/` |
| T2 站点迁入 `apps/web` | done | `git mv` 保留历史，根级应用文件全部移走 |
| T3 抽出 `packages/content` | done | 8 个文件迁入包内；新增 `src/index.ts` 显式导出 |
| T4 web 侧引用改写 | done | 12 个文件 import 改写，`@/content` 与 `@/types` 命中归零 |
| T5 包配置 | done | 两包 `package.json` / `tsconfig` / `vitest.config.ts` |
| T6 lockfile 切换 | done | `package-lock.json` 删除，`pnpm-lock.yaml` 生成，`pnpm install` 退出 0 |
| T7 CI + 契约测试 | done | `deploy.yml` 改 pnpm + turbo + `apps/web/dist`；契约测试重写 |
| T8 README 同步 | done | 目录结构 / 命令 / 部署说明改写 |
| T9 全量验证 | done | 见 `verification/verification.md` |

## 2. 新增文件

| 文件 | 说明 | 对应 spec |
|------|------|----------|
| `pnpm-workspace.yaml` | workspace 成员 + `allowBuilds.esbuild` | IN-1 |
| `turbo.json` | 5 个任务，跨包 `inputs`，`build.env=[BASE_PATH]` | IN-1、4.4 |
| `tsconfig.base.json` | 共享 compilerOptions | IN-1、4.7 |
| `apps/web/package.json` | `@skill-hub/web`，9 运行时依赖 + `workspace:*` | IN-6、4.2 |
| `apps/web/tsconfig.json` | `extends ../../tsconfig.base.json` + `@/*` | 4.7 |
| `apps/web/tsconfig.app.json` | `extends ./tsconfig.json` + composite + node types | 4.7 |
| `packages/content/package.json` | `@skill-hub/content`，`exports` 三条件 | 4.2、4.5 |
| `packages/content/tsconfig.json` | `types ["vite/client"]` | 4.7 |
| `packages/content/vitest.config.ts` | `environment: node` | 4.3 |
| `packages/content/src/index.ts` | 公开 API barrel（显式列举） | 4.5 |
| `pnpm-lock.yaml` | pnpm 11 lockfile | IN-5 |

## 3. 移动 / 重命名（`git mv`）

根 → `apps/web/`：`src/`、`index.html`、`vite.config.ts`、`tsconfig.json`、`tsconfig.app.json`。

`apps/web/src` → `packages/content/src`：

| 原路径 | 新路径 |
|--------|--------|
| `src/content/adapters/skill-adapter.ts` (+test) | `packages/content/src/adapters/skill-adapter.ts` (+test) |
| `src/content/config/site-config.ts` (+test) | `packages/content/src/config/site-config.ts` (+test) |
| `src/content/skills/load-skill-records.ts` (+test) | `packages/content/src/skills/load-skill-records.ts` (+test) |
| `src/types/content.ts` | `packages/content/src/types/content.ts` |
| `src/types/skill.ts` | `packages/content/src/types/skill.ts` |

## 4. 修改文件（逐 hunk 映射）

| 文件 | 改动 | 对应 spec |
|------|------|----------|
| `package.json` | 根包改为 private 编排入口，仅 `turbo` 依赖 | IN-1、4.3 |
| `.gitignore` | +`.turbo/` | IN-10 |
| `.github/workflows/deploy.yml` | pnpm setup / install / build / artifact 路径 | IN-7、5.6 |
| `apps/web/vite.config.ts` | 测试 `poolOptions.forks.execArgv` + 条件判断 | 5.2（见第 6 节） |
| `apps/web/src/env.d.ts` | 删除已无消费方的 `*.yaml?raw` 声明 | 清理闭包 |
| `apps/web/src/test/static-delivery-workflow.test.ts` | 路径解析 + 断言改新契约 | IN-8、5.7 |
| `apps/web/src/{views/*.vue,components/common/AppHeader.vue,router/index*.ts,features/skills/**}` | 仅 import 行 | IN-4 |
| `packages/content/src/{adapters,config,skills,types}/*.ts` | 相对 import + `_data` 层级 3→4 | IN-4、4.6 |
| `README.md` | 目录结构 / 安装 / 验证 / 部署 | IN-9、5.8 |

## 5. 删除

| 路径 | 原因 |
|------|------|
| `package-lock.json` | 由 `pnpm-lock.yaml` 取代 |
| 根 `node_modules/` | npm 扁平布局与 pnpm 符号链接布局不兼容 |
| 根 `dist/` | 旧单包产物，避免与 `apps/web/dist` 混淆 |
| `tsconfig.app.tsbuildinfo` | 旧增量构建缓存 |
| `apps/web/src/content/` | 已整体迁出 |

## 6. 执行期发现并闭环的缺陷（self-healing iteration 1-2）

| ID | 分类 | 现象 | 根因 | 处置 | 归属阶段 |
|----|------|------|------|------|---------|
| D-1 | runtime-error | `static-delivery-workflow.test.ts` 报 `The URL must be of scheme file` | jsdom 环境下 `import.meta.url` 不是 `file:` URL | 改为从 `process.cwd()` 向上查找 `.github/workflows/deploy.yml` | execute（T7） |
| D-2 | technical-debt-blocker | `theme.test.ts` 3 个用例 `window.localStorage` undefined（迁移前基线同样失败） | Node 26 默认启用实验性 Web Storage，其 `localStorage` 全局在未提供 `--localstorage-file` 时恒为 `undefined`，并遮蔽 jsdom 的 storage | 在 `apps/web/vite.config.ts` 的 vitest 配置中，仅当检测到该遮蔽时给 worker 传 `--no-experimental-webstorage` | execute（T5） |
| D-3 | build-config-error | `pnpm install` 退出 1：`ERR_PNPM_IGNORED_BUILDS esbuild` | pnpm 11 已用 `allowBuilds` 取代 `onlyBuiltDependencies` | 用 `pnpm approve-builds esbuild` 让 pnpm 自行写入 `allowBuilds: { esbuild: true }` | execute（T6） |
| D-4 | code-organization-error | `packages/content/src/types/skill.ts` 残留 `@/types/content` | 首轮批量改写漏掉该文件 | 改为 `./content` | execute（T4） |

自愈轮次：2 轮（D-1/D-3/D-4 在第 1 轮验证中暴露，D-2 在第 1 轮即发现并同批修复）。未触及 bounded-loop 上限。

## 7. 未在本请求范围内处理（记录而非修改）

| 项 | 说明 |
|----|------|
| `.agents/skills/**` 的既有改动 | 工作区在本次会话开始前已存在删除 / 修改 / 新增（`ai-video-production-framework` 删除、新增 3 个 prompt 类 skill 等），非本次迁移产生，未触碰 |
| `PRD.md` | 冻结需求快照，未修改（见 `spec/clarifications.md` Q3） |
| `_data/skills/` 空目录 | 既有状态，未处理 |
| `scripts/generate-real-skill-data.mjs` | 读写路径保持不变（`_data` 未迁移） |

## 8. 回滚方式

`git reset --hard <pre-migration-sha>` 即可完全回退；本次无数据迁移、无不可逆副作用。
