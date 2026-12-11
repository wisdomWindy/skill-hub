# Spec：Node 版本统一为 26（S1 compact）

- 请求：`change-node-26-pin`｜产品可见 delta：**none**

## 1. 范围

| ID | 文件 | 变更 |
|----|------|------|
| IN-1 | `.node-version` | `24` → `26` |
| IN-2 | `.nvmrc` | `24` → `26` |
| IN-3 | 根 `package.json` | `engines.node`: `>=24.0.0` → `26.x` |
| IN-4 | `apps/web/package.json` | `@types/node`: `^24.0.15` → `^26.6.12` |
| IN-5 | `.github/workflows/deploy.yml` | `node-version: 24` → `26` |
| IN-6 | `apps/web/src/test/static-delivery-workflow.test.ts` | +1 断言 `node-version: 26` |
| IN-7 | `README.md` | Node 要求句改 26 |
| IN-8 | `pnpm-lock.yaml` | 由 `pnpm install` 更新（@types/node 解析结果） |

范围外：版本矩阵、pnpm/turbo/vite/ts 升级、源码逻辑、测试用例内容、Web Storage 规避逻辑。

## 2. Source grounding

| 项 | 标签 | 引用 |
|----|------|------|
| IN-1..IN-7 | source-backed / source-derived | SRC-1、SD-1、SD-2 |
| IN-8 | source-derived | SD-3 |

## 3. 行为合同

1. Node 运行时要求为 **26.x**；`engines.node` 收严后，Node 24 与 27 均不再是受支持版本。
2. CI 使用 `node-version: 26`，与本地 `.nvmrc` / `.node-version` 一致。
3. `@types/node` 主线为 26，使 Node 26 的内置 API 类型可用。
4. 测试、类型检查、构建行为不因版本变更而改变：仍为 8 个测试文件 / 27 用例、两包 typecheck 通过、构建 9 页。
5. 部署契约测试必须锁定 CI Node 版本：workflow 中 `node-version` 一旦被改回或删除，测试失败。

## 4. 验收标准

| AC | 标准 |
|----|------|
| AC-1 | `.node-version` 与 `.nvmrc` 内容均为 `26` |
| AC-2 | 根 `package.json` 的 `engines.node` 为 `26.x` |
| AC-3 | `deploy.yml` 的 `node-version` 为 `26`，`pnpm test` / 构建 / 产物路径等其余条款不变 |
| AC-4 | `@types/node` 为 `^26.x`；`pnpm install` 后 lockfile 已更新且 `--frozen-lockfile` 可用 |
| AC-5 | `pnpm test` 27 用例全绿（含新断言）；删改 workflow 的 node-version 会使契约测试失败 |
| AC-6 | `pnpm typecheck` 通过；`pnpm build` 仍 9 页 |
| AC-7 | README 说明 Node 26；全仓配置/文档无残留 Node 24 pin（`docs/requests/**` 历史工件除外） |

## 5. 质量约束

- 只改版本字面量与文档，不改任何源码逻辑。
- 版本写法与既有风格一致（`engines` 用 `26.x`，CI 用 `26`）。
- 契约断言锚定 `node-version: 26`，与既有 `version: 11.28.5` 断言同粒度。
- 不引入 `.nvmrc` 之外的第二套版本来源。

## 6. Risks

| 风险 | 缓解 |
|------|------|
| `@types/node` 升级引发类型错误 | 升级后立即 `pnpm typecheck`；若报错且非本请求范围，回退类型包并记录 |
| 本地已无 Node 24 无法回归验证旧版本 | 本次目标即放弃 Node 24 支持，不验证旧版本 |
| CI 首次在 Node 26 运行可能暴露环境差异 | 本地即 Node 26，已覆盖相同运行时；Web Storage 规避按能力检测 |
| `engines` 收严到 `26.x` 会让 Node 27 出现 engine 警告 | 有意为之（TA-1）；未来升级需重跑本请求同类变更 |
