# Plan：生成器别名 + 契约测试门禁

- 上游：`spec/spec.md`（approved）、`design/architecture-design.md`
- 产品可见 delta：none

---

## 0. 任务概览

| ID | 任务 | 依赖 | 验收 |
|----|------|------|------|
| T1 | 拆分并迁移生成器到 `packages/content/scripts/` | — | AC-1、AC-8 |
| T2 | `generate:skills` 别名（包 + 根） | T1 | AC-2 |
| T3 | 契约测试 + vitest include | T1 | AC-3、AC-4、AC-5 |
| T4 | README 同步 | T2 | AC-7 |
| T5 | 全量验证（含负向对照） | T1-T4 | AC-1..AC-8 |

---

## T1 拆分并迁移生成器

**目标**：逻辑可 import、CLI 行为不变、归属 content 包。

**步骤**

1. 新建 `packages/content/scripts/`。
2. 拆出 `skill-records.mjs`：导出 `baseTags`、`skillPresentations`、`parseSkillName`、`resolvePresentation`、`renderSkillRecord`、`listSkillNames`、`removeOrphanRecords`、`generateSkillRecords`；映射表原样搬入。
3. 新建 `generate-skill-records.mjs`：由自身位置解析 `packageRoot` → `repoRoot` → `skillsRoot`，调用 `generateSkillRecords`，打印与迁移前一致的汇总行。
4. `git rm scripts/generate-real-skill-data.mjs`，删除空目录 `scripts/`。

**约束**：生成结果逐字节不变（字段、文案、键顺序、空行）。不新增字段，不改记录格式。

**验证**：迁移前后 `skills/*/SKILL.yaml` 哈希一致。

```mermaid
flowchart LR
  A[开始] --> B[建 content/scripts]
  B --> C[拆出纯模块 skill-records.mjs]
  C --> D[写 CLI 入口]
  D --> E[删除根 scripts 与旧脚本]
  E --> F{7 份哈希未变?}
  F -->|否| C
  F -->|是| G[成功出口]
```

---

## T2 脚本别名

1. `packages/content/package.json`：`"generate:skills": "node scripts/generate-skill-records.mjs"`。
2. 根 `package.json`：`"generate:skills": "pnpm --filter @skill-hub/content generate:skills"`。

**验证**：根 `pnpm generate:skills` 退出 0 且输出 `Generated 7 skill records in skills`。

```mermaid
flowchart LR
  A[开始] --> B[content 包加脚本]
  B --> C[根加委托脚本]
  C --> D{根命令可用?}
  D -->|否| C
  D -->|是| E[成功出口]
```

---

## T3 契约测试

**文件**：`packages/content/scripts/skill-records.test.mjs`；`vitest.config.ts` include 增加 `scripts/**/*.test.mjs`。

**用例（spec 第 5 节 T-1..T-8）**

| ID | 内容 | 是否写盘 |
|----|------|---------|
| T-1 | 7 条记录 id 集合 | 否 |
| T-2 | 渲染结果 === 已提交 `SKILL.yaml`（漂移） | 否 |
| T-3 | `installCommand` / `fullDesc` 路径 | 否 |
| T-4 | `usageExamples[0].code` 来自 frontmatter name | 否 |
| T-5 | 分类 ∈ `skills/config.yaml` | 否 |
| T-6 | 临时目录幂等 | 仅 tmp |
| T-7 | 临时目录孤儿清理边界 | 仅 tmp |
| T-8 | 未知技能回退 | 否 |

测试定位仓库根：自测试目录向上查找 `pnpm-workspace.yaml`。

**验证**：`pnpm test` 中 content 包由 3 文件变 4 文件，全部通过。

```mermaid
flowchart TD
  A[开始] --> B[写测试文件 8 用例]
  B --> C[扩展 vitest include]
  C --> D[pnpm test]
  D --> E{全绿?}
  E -->|否| F{失败属逻辑还是断言?}
  F -->|逻辑| G[回 T1 修模块] --> D
  F -->|断言| B
  E -->|是| H[负向对照：篡改一条记录]
  H --> I{测试失败?}
  I -->|否| J[强化漂移用例] --> D
  I -->|是| K[用 pnpm generate:skills 恢复]
  K --> L[成功出口]
```

---

## T4 README

| 位置 | 改动 |
|------|------|
| 目录表 | 删除根 `scripts` 行；`packages/content` 行注明生成器位置 |
| Content Maintenance | 命令改 `pnpm generate:skills`；说明生成器位于 `packages/content/scripts/` |

```mermaid
flowchart LR
  A[开始] --> B[改目录表]
  B --> C[改生成命令与路径说明]
  C --> D{README 仍提根 scripts?}
  D -->|是| B
  D -->|否| E[成功出口]
```

---

## T5 全量验证

顺序：`pnpm generate:skills`（哈希不变）→ `pnpm test` → 负向对照与恢复 → `pnpm typecheck` → `pnpm build`（9 页）→ 残留搜索（`scripts/generate-real-skill-data`）→ `git status` 范围复核。

**失败回流**：模块行为 → T1；断言 → T3；命令 → T2；文档 → T4。

```mermaid
flowchart LR
  A[开始] --> B[generate:skills 幂等]
  B --> C[test]
  C --> D[负向对照 + 恢复]
  D --> E[typecheck]
  E --> F[build 9 页]
  F --> G[残留与 diff 复核]
  G --> H{AC 全过?}
  H -->|否| I[回流 T1-T4] --> B
  H -->|是| J[写 verification / review]
```

---

## 验证策略

| 层 | 手段 | 覆盖 |
|----|------|------|
| 数据一致性 | 迁移前后哈希 + T-2 漂移用例 | 生成结果零漂移 |
| 行为 | T-6/T-7 临时目录 | 幂等与孤儿清理边界 |
| 命令 | 根 `pnpm generate:skills` | 别名可用与路径解析 |
| 门禁 | 负向对照 | 测试真的会因漂移失败 |
| 回归 | `pnpm typecheck` + `pnpm build` | 站点不受影响 |

## 回滚

`git reset --hard`（无数据变更，仅脚本与文档）。

## Self-healing

`execute → verify → review → owning stage → execute`，上限 7 次。
