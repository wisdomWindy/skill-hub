# 请求：把当前项目改成 pnpm + Turborepo 架构

## 一、请求来源

| 项目 | 内容 |
|------|------|
| 请求类型 | direct-change（用户直接变更指令，无 PRD） |
| 来源 | 用户对话指令 |
| 用户原话 | 「把当前项目改成pnpm+Turborepo架构」 |
| 澄清确认 | 用户选择：布局 = `apps/web` + 根级公共配置；内容层 = 抽成 `packages/content` |
| 创建日期 | 2026-12-11 |
| speed_profile | S3 broad（构建体系迁移 + 全量 import 改写 + CI 变更，架构敏感） |

## 二、目标（goal contract）

把当前单包 Vue 3 + Vite SSG 站点改造成 pnpm workspace + Turborepo 驱动的 monorepo：

1. 包管理器由 npm 切换为 pnpm（`package-lock.json` → `pnpm-lock.yaml`）。
2. 引入 Turborepo 作为根级任务编排器（`turbo.json`）。
3. 站点应用整体迁入 `apps/web/`。
4. 内容层（`src/content/**` 及其类型、对应 `_data` 数据）抽成 `packages/content/`（包名 `@skill-hub/content`）。
5. 根目录只保留 workspace 公共配置（`pnpm-workspace.yaml`、`turbo.json`、`tsconfig.base.json`）。

## 三、初始 done signal（可观察完成条件）

| # | 完成信号 | 观察方式 |
|---|---------|---------|
| D1 | `pnpm install` 在仓库根成功，产出 `pnpm-lock.yaml`，`package-lock.json` 已移除 | 命令退出码 0 |
| D2 | `pnpm test` 通过（根 turbo 聚合两包测试） | 命令退出码 0，测试数量不低于迁移前 |
| D3 | `pnpm typecheck` 通过 | 命令退出码 0 |
| D4 | `pnpm build` 通过并产出 `apps/web/dist` 静态站点 | 退出码 0 + 产物文件存在 |
| D5 | `BASE_PATH=/skill-hub/ pnpm build` 通过（GitHub Pages 子路径场景） | 退出码 0 |
| D6 | 站点构建产物与迁移前功能等价（路由页数、技能记录数、首页/列表/详情可静态产出） | 产物对比 + 构建日志 |
| D7 | `.github/workflows/deploy.yml` 使用 pnpm + turbo 且发布 `apps/web/dist` | 文件内容 + 契约测试 |
| D8 | `README.md` 的安装/验证/部署说明与真实实现一致 | 文档与命令对照 |

## 四、触发条件

- 用户提出把项目改成 pnpm + Turborepo 架构。
- 当前仓库是可构建的前端单包项目，具备迁移到 workspace 的完整代码与测试基线。

## 五、最小上下文

| 来源 | 用途 |
|------|------|
| 根 `package.json`、`tsconfig*.json`、`vite.config.ts`、`index.html` | 当前单包构建配置基线 |
| `src/content/**`、`src/types/**` | 待抽出的内容层及其类型 |
| `src/**` 全部对 `@/content`、`@/types` 的引用 | import 改写闭包 |
| `_data/config.yaml`、`_data/real-skills/**` | 内容层数据源 |
| `.github/workflows/deploy.yml` | CI 与产物路径契约 |
| `src/test/static-delivery-workflow.test.ts` | 现有部署契约测试（需适配） |
| `README.md` | 文档一致性（doc-implementation parity） |
| `scripts/generate-real-skill-data.mjs` | 内容数据生成器（输出路径随迁移改变） |

## 六、预期人工交接点

| 交接点 | 状态 |
|--------|------|
| 目标布局选型（`apps/web` + 根配置） | 已在 intake 前由用户确认 |
| 内容层是否抽包 | 已在 intake 前由用户确认（抽成 `packages/content`） |
| 后续 spec / plan 审批 | 框架自动审批，不打断用户 |
| 唯一保留的人工确认项 | 无；剩余决策均为可逆、非用户可见的技术选择，记录于 `spec/clarifications.md` |

## 七、为什么跳过 PRD-only 阶段

- 本请求是稳定、边界清晰的技术架构变更指令，无 PRD 文档，无多模块业务需求。
- 因此不进入 `requirement-analysis` 与 `requirement-splitting`，直接用请求本身作为交付单元。
- 本请求不是页面导向（无布局 / 视觉 / 交互结构变更），因此不进入 `page-design`。
- 本请求涉及包边界、文件归属、依赖方向、构建拓扑与类型策略，属于架构敏感需求，因此 `spec` 后必须进入 `architecture-design`。

## 八、范围边界（closed-world）

本次**只做**上述 goal contract 列出的构建体系与包结构迁移，以及使其可运行、可验证、文档一致所必需的最小改动。

明确**不做**：

- 不改任何页面的布局、样式、文案、交互。
- 不改技能数据内容、分类、记录数量。
- 不新增功能、不改路由、不改 store 行为。
- 不顺带升级 Vue / Vite / Tailwind / TypeScript 主版本。
- 不重构 `src/features`、`src/views`、`src/utils` 的业务逻辑。
- 不引入 CI 之外的发布流水线。
