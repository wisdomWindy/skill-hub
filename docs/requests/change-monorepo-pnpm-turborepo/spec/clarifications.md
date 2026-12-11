# Clarifications：pnpm + Turborepo 架构迁移

## 已定决策（framework 自动批准的记录，非用户审批）

| ID | 问题 | 决策 | 依据 | 可逆性 |
|----|------|------|------|--------|
| Q1 | `_data/` 留在仓库根还是迁入 `packages/content/data/`？ | **留在仓库根** | `PRD.md` FR4.1/FR4.2 与 `README.md` 27-29 行都以根 `_data/` 为内容位置；其上游 `.agents/skills` 也在根。迁走造成文档失真与无收益 diff | 高（纯移动） |
| Q2 | `@skill-hub/content` 用源码消费还是预构建 dist？ | **源码消费**（`exports` → `src/index.ts`） | `?raw` 与 `import.meta.glob` 必须在最终 bundler 内解析；预构建会产生双构建与 sourcemap 断链 | 高 |
| Q3 | 是否同步修改 `PRD.md`？ | **不修改** | PRD 是冻结的需求快照（v1.0.0，2026-07-07），已与实现存在既有偏差（如 PRD 描述的管理后台、`_data/skills/` 与实现的 `_data/real-skills/`）。实现文档职责由 `README.md` 承担；在 PRD 中逐处修补会引入与本次迁移无关的大 diff | 高 |
| Q4 | content 包是否需要 `build` 任务？ | **不需要** | 源码消费型包没有构建产物；造一个 `tsc --emitDeclarationOnly` 的空产物只为伪造 turbo 图边，属于框架禁止的无变化轴结构。依赖关系由 `typecheck` 的 `^typecheck` 边与 build 的显式 `inputs` 表达 | 高 |
| Q5 | `engines.node` 如何处理？ | **放宽为 `>=24.0.0`**，`.nvmrc`/`.node-version` 保持 `24`，CI 固定 `node-version: 24` | 当前开发机为 Node 26；保留 `24.x` 会在每条 pnpm 命令产生 engine 警告。下限仍为 24，不降低实际支持面 | 高 |
| Q6 | web 包是否保留 `yaml` 依赖？ | **移除** | 迁移后 `yaml` 只被 `packages/content` 使用 | 高 |
| Q7 | 是否删除 `node_modules` 重装？ | **删除后由 pnpm 重装** | npm 的扁平布局与 pnpm 符号链接布局不兼容，混用会产生解析歧义 | 高（可重装） |
| Q8 | content 包测试环境？ | **`node`** | 3 个测试均为纯函数，无 DOM 依赖 | 高 |

## 开放问题

无。本请求不新增产品可见内容，不存在需要回退到人工确认的产品语义缺口。

## 记录在案的既有偏差（非本次引入，不处理）

| 项 | 现状 |
|----|------|
| PRD 描述的管理后台 / Axios / Octokit / OAuth | 实现中不存在（当前为纯静态单维护者站点） |
| PRD FR4.1 `_data/skills/` | 实现使用 `_data/real-skills/`，`_data/skills/` 为空目录 |
| PRD §10.7 CI 样例使用 `pnpm/action-setup@v2` + Node 20 + `./dist` | 与迁移后 `pnpm/action-setup@v4` + Node 24 + `./apps/web/dist` 不一致；本次以 `spec/spec.md` 5.6 为准 |
