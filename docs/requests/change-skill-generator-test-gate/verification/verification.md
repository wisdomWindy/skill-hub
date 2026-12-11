# Verification：生成器别名 + 契约测试门禁

- 验证对象：`spec/spec.md` AC-1..AC-8
- 环境：Windows / Node v26.13.1 / pnpm 11.28.5 / turbo 2.11.14 / PowerShell 5.1

---

## 1. 验收标准逐项

| AC | 标准 | 验证方式 | 结果 | 证据 |
|----|------|---------|------|------|
| AC-1 | 根 `pnpm generate:skills` 退出 0，输出 `Generated 7 skill records in skills`，产物哈希不变 | 实跑 + 哈希 | **pass** | `exit=0`；输出该行；`skills/` 全量哈希前后差异 **0** |
| AC-2 | content 包与根均含 `generate:skills`，根为 `pnpm --filter` 委托 | 读配置 | **pass** | content：`"generate:skills": "node scripts/generate-skill-records.mjs"`；根：`"generate:skills": "pnpm --filter @skill-hub/content generate:skills"` |
| AC-3 | `pnpm test` 全绿，content 测试文件由 3 增至 4 | 实跑 turbo | **pass** | content：4 文件 / 15 用例（新增 `scripts/skill-records.test.mjs` 8 用例）；web：4 文件 / 12 用例；合计 8 文件 / 27 用例，0 失败；`Tasks: 2 successful` |
| AC-4 | 负向对照：篡改记录 → 失败；恢复后通过 | 实跑 | **pass** | 追加 `tampered: true` 后：`renders every committed record byte for byte` 失败，`Tests 1 failed / 14 passed`，`exit=1`；`pnpm generate:skills` 恢复后哈希与篡改前一致（`True`），复跑 `Tests 15 passed`，`exit=0` |
| AC-5 | 测试运行前后仓库 `skills/` 哈希不变 | 哈希对比 | **pass** | 测试运行前后差异 **0**（漂移用例只读；幂等与孤儿用例只在 tmp） |
| AC-6 | `pnpm typecheck` 通过；`pnpm build` 9 页 | 实跑 | **pass** | typecheck `Tasks: 2 successful`；build `Rendering Pages... (9)`，详情页 7 个 |
| AC-7 | README 用 `pnpm generate:skills`，目录表无根 `scripts` 行 | 文本检查 | **pass** | `pnpm generate:skills` 命中 1 处（命令代码块）；`node scripts/generate*` / `generate-real-skill-data` 命中 0；`` ^\| `scripts` `` 行不存在 |
| AC-8 | 根 `scripts/` 删除，全仓无旧脚本引用 | 文件检查 + 搜索 | **pass** | `Test-Path scripts = False`；`generate-real-skill-data` 在 apps/packages/skills/.github/README/package.json 中命中 0 |

## 2. 契约测试用例结果

`packages/content/scripts/skill-records.test.mjs`（8 用例全通过）：

| ID | 用例 | 结果 |
|----|------|------|
| T-1 | 恰好覆盖 7 个暴露技能，不含 `agent-ai-video-production-framework` | pass |
| T-2 | 每条记录渲染结果与已提交文件逐字节一致（漂移门禁） | pass（且负向对照证明会失败） |
| T-3 | `installCommand` / `fullDesc` 指向 `skills/<name>`，`id` / `status` 正确 | pass |
| T-4 | `usageExamples[0].code` 等于 `$` + frontmatter name | pass |
| T-5 | `category` ∈ `skills/config.yaml` 分类 | pass |
| T-6 | 临时目录连续两次生成幂等 | pass |
| T-7 | 孤儿元数据被删、目录保留、`config.yaml` 与所有 `SKILL.md` 不变、有效记录被重写 | pass |
| T-8 | 未映射技能回退（`devtools` / `工作流` / frontmatter name） | pass |

## 3. 行为等价（重构未改变产物）

| 项 | 结果 |
|----|------|
| 迁移前后 7 份 `SKILL.yaml` SHA256 | 全部一致 |
| CLI 汇总输出 | 与迁移前相同 |
| 站点页数 | 9 页（7 详情）与迁移前一致 |
| 生成器写入边界 | 仍只写 `skills/*/SKILL.yaml`（T-7 断言 + AC-5 哈希） |

## 4. 反向 source-grounding 审计

| 变更 | 产品可见 | 授权 |
|------|---------|------|
| `generate:skills` 别名（包 + 根） | 否 | SRC-2、SRC-4 |
| 生成器拆分与迁移 | 否（产物零漂移） | SD-1、TA-1 |
| 契约测试 + vitest include | 否 | SRC-3、SRC-4 |
| README 命令与目录表 | 否（实现文档） | SRC-2 |
| 根 `scripts/` 删除 | 否 | SD-4 |

结论：`source grounding compliance: pass`，`product-content delta: none`（已用产物哈希证明）。

## 5. 记录在案的例外

| 项 | 说明 |
|----|------|
| `packages/content/scripts/*.mjs` 不在 `tsc` 范围 | 有意（clarifications Q6）；行为由 8 用例锁定 |
| 测试无法覆盖「CLI 入口路径解析」 | 由 AC-1 实跑覆盖，非缺失 |

## 6. self-healing 评估

| 项 | 结果 |
|----|------|
| 迭代次数 | 2（execute 内修夹具缺陷 1 次；无跨阶段回流） |
| 未闭环 blocker | 0 |
| self-healing loop compliance | **pass** |

## 7. 结论

**AC-1..AC-8 全部 pass。** 可进入 review。

## 8. 测量维度

| 已测量 | 未测量 |
|--------|--------|
| 别名退出码与产物哈希 | 别名在 CI 中的执行（CI 未加该步骤） |
| 8 个契约用例通过 + 1 次负向对照 | 变异测试（mutation）覆盖率 |
| 测试运行前后仓库哈希 | 测试在 Node 24 下的行为（本地 Node 26） |
| typecheck / build / 页数 | 远程缓存 |
