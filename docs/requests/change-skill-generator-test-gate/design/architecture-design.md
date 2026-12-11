# Architecture Design：生成器别名 + 契约测试门禁

- 上游：`spec/spec.md`（approved）
- 只决定归属与结构，不改写 spec 的行为、字段与验收标准。

---

## 1. Ownership map（变化）

| 资产 | 迁移前 owner | 迁移后 owner |
|------|-------------|-------------|
| 记录生成逻辑 | 仓库根 `scripts/`（无主人） | `packages/content/scripts/skill-records.mjs` |
| CLI 入口 | 同文件 | `packages/content/scripts/generate-skill-records.mjs` |
| 生成器测试 | 无 | `packages/content/scripts/skill-records.test.mjs` |
| 命令入口 | 无 | 根 `generate:skills` → content 包 `generate:skills` |
| 数据（`skills/`） | 仓库根 | 不变 |

生成器从「仓库级游离脚本」变为「内容包的维护工具」，与它唯一服务的数据（`skills/*/SKILL.yaml`）同属一个 owner。

---

## 2. 依赖方向

| from | to | 允许 |
|------|----|------|
| `packages/content/scripts/*.mjs` | `skills/**` | ✅ 读写 `SKILL.yaml` |
| `packages/content/scripts/*.mjs` | `packages/content/src/**` | ❌ 不 import 应用源码（避免脚本依赖 TS 构建链） |
| `packages/content/src/**` | `scripts/**` | ❌ 运行时不得依赖生成器 |
| 根 | content 包 | ✅ 仅通过 `pnpm --filter` 调用命令 |
| 测试 | `skill-records.mjs` | ✅ 同目录 import |

无环：`data → 生成器 → 测试`，应用运行时链 `src → skills` 与生成链互不交叉。

---

## 3. 模块结构

```
packages/content/
├── scripts/
│   ├── skill-records.mjs           # 纯逻辑 + 文件系统编排（导出 8 个符号）
│   ├── generate-skill-records.mjs  # CLI 入口，仅解析路径 + 打印汇总
│   └── skill-records.test.mjs      # 8 个契约用例
├── src/…                           # 不变
├── vitest.config.ts                # include 增加 scripts/**/*.test.mjs
└── package.json                    # + generate:skills
```

---

## 4. ADR

### ADR-1：生成器归入内容包，逻辑与入口分离

- **问题**：当前脚本单文件、顶层副作用、函数不导出，无法测试；也不属于任何 workspace 包，跑不进 `pnpm test` 门禁。
- **选择**：拆成「可 import 的纯模块」+「薄 CLI 入口」，整体放入 `packages/content/scripts/`。
- **备选**：① 留在根 `scripts/`，测试跨包 import（TS 解析 `.mjs` 需声明、且测试无法进入任何包的 test 任务）；② 在仓库根新建测试包（为 1 个脚本引入第 3 个包）。
- **为何最小充分**：不改包数量、不引入 runner，脚本与其唯一数据同 owner，测试自然进入已有 `test` 任务。
- **代价**：根 `scripts/` 消失；README 需同步（IN-7）。
- **回滚**：把两个 `.mjs` 合回单文件并移回根，删测试即可。

### ADR-2：漂移检查用「渲染 vs 已提交文件」，不跑 CLI

- **选择**：测试直接调用 `renderSkillRecord` 与已提交 `SKILL.yaml` 比对。
- **理由**：只读、零副作用、失败信息精确到文件；避免测试执行写操作导致仓库被改。
- **代价**：测不到「入口脚本的路径解析」，由 AC-1 的实跑覆盖。

### ADR-3：写副作用集中在两个函数

- `removeOrphanRecords`：仅删 `skills/*/SKILL.yaml`（无同级 `SKILL.md`）。
- `generateSkillRecords`：写 7 个 `SKILL.yaml` + 调孤儿清理。
- 其余导出均为纯函数（可无文件系统测试）。测试中「临时目录」只用于这两个函数。

### ADR-4：测试定位仓库根用「向上找 `pnpm-workspace.yaml`」

- 理由：turbo 以 `packages/content` 为 cwd 执行 `test`，直接 `process.cwd()` 会错位；沿用本仓库已有的向上查找惯例。

---

## 5. 复杂度预算

| 项 | 上限 | 实际 |
|----|------|------|
| 新增包 | 0 | 0 |
| 新增目录 | 1 | `packages/content/scripts/` |
| 新增文件 | 3 | 纯模块 / 入口 / 测试 |
| 删除文件 | 1 | 根 `scripts/generate-real-skill-data.mjs` |
| 新增公开 API | 0 | 内容包 `exports` 不变 |
| 新增测试依赖 | 0 | 复用 vitest |

## 6. 风险与未决

| 风险 | 处置 |
|------|------|
| 拆分后输出漂移 | AC-1 哈希 + T-2 漂移用例 + 构建 9 页 |
| 测试写仓库 | 仅临时目录；AC-5 前后哈希 |
| 根命令与包命令不一致 | 根仅委托，不重复路径逻辑 |

未决问题：无。
