# Spec：生成器别名 + 契约测试门禁

- 请求：`change-skill-generator-test-gate`
- 产品可见 delta：**none**

---

## 1. 范围

| ID | 内容 |
|----|------|
| IN-1 | 生成器拆为 `packages/content/scripts/skill-records.mjs`（纯逻辑，可 import）+ `packages/content/scripts/generate-skill-records.mjs`（CLI 入口） |
| IN-2 | 删除根 `scripts/generate-real-skill-data.mjs` 与空目录 `scripts/` |
| IN-3 | `packages/content/package.json` 增加 `generate:skills` |
| IN-4 | 根 `package.json` 增加 `generate:skills`（委托 content 包） |
| IN-5 | 新增 `packages/content/scripts/skill-records.test.mjs`（契约测试 T-1..T-7） |
| IN-6 | `packages/content/vitest.config.ts` 的 `include` 增加 `scripts/**/*.test.mjs` |
| IN-7 | `README.md` 改用 `pnpm generate:skills`，目录表去掉根 `scripts` 行 |

范围外：不改记录内容与格式、不改技能正文、不改站点代码、不改分类、不恢复 `.agents/skills`、不同步 `PRD.md`。

---

## 2. Source grounding

| 合同 | 标签 | 引用 |
|------|------|------|
| `generate:skills` 别名 | source-backed | SRC-2、SRC-4 |
| 契约测试（幂等 / id 集合 / 文案来源） | source-backed | SRC-3、SRC-4 |
| 生成器移入 content 包并可 import | source-derived | SD-1、TA-1 |
| 测试只读、不写仓库 | source-derived | SD-3 |
| 删除根 `scripts/` | source-derived | SD-4 |

---

## 3. 脚本合同

| 位置 | 脚本 | 命令 | 行为 |
|------|------|------|------|
| `packages/content` | `generate:skills` | `node scripts/generate-skill-records.mjs` | 在仓库根解析 `skills/`，生成 7 条记录 |
| 根 | `generate:skills` | `pnpm --filter @skill-hub/content generate:skills` | 同上，作为唯一入口 |

入口输出必须与迁移前一致：

```
Generated <n> skill records in skills
[Removed orphan records: <names>]     // 仅当清理发生时
```

生成结果（字段、文案、格式、顺序）必须与迁移前逐字节相同，**不得**因本次重构改变任何 `SKILL.yaml`。

---

## 4. 模块合同（`skill-records.mjs` 导出）

| 导出 | 类型 | 职责 |
|------|------|------|
| `baseTags` | `string[]` | 固定标签 `['本地技能','agent']` |
| `skillPresentations` | 对象映射 | 目录名 → `{ displayName, shortDesc, category, tag }` |
| `parseSkillName(source, fallback)` | 纯函数 | 从 frontmatter 取 `name` |
| `resolvePresentation(skillName, triggerName)` | 纯函数 | 命中映射表或回退 |
| `renderSkillRecord({ skillName, source, skillsRoot, repoRoot })` | 纯函数 | 返回记录 YAML 文本 |
| `listSkillNames(skillsRoot)` | 读文件系统 | 含 `SKILL.md` 的直接子目录，按名排序 |
| `removeOrphanRecords(skillsRoot)` | 写副作用 | 删除无 `SKILL.md` 的 `SKILL.yaml`，返回被删目录名 |
| `generateSkillRecords({ skillsRoot, repoRoot })` | 写副作用 | 写全部记录 + 清孤儿，返回 `{ generated, removed }` |

约束：

- 除 `removeOrphanRecords` / `generateSkillRecords` 外不得有文件系统写操作。
- 只写 `skills/<name>/SKILL.yaml`；不写 `SKILL.md`、`config.yaml` 或任何深层文件。
- 路径一律由入参解析，不读 `process.cwd()`。

---

## 5. 测试合同

测试文件：`packages/content/scripts/skill-records.test.mjs`。全部用例必须通过且**不得写仓库内文件**。

| ID | 用例 | 断言 |
|----|------|------|
| T-1 | 记录的 id 集合 | 与 7 元组完全一致，且 `agent-ai-video-production-framework` 不存在 |
| T-2 | 生成结果与已提交文件一致（漂移检查） | 对每个技能：`renderSkillRecord(...)` 输出 === `skills/<name>/SKILL.yaml` 内容 |
| T-3 | 安装路径与来源路径 | 每条 `installCommand === '本地路径：skills/<name>'`；`fullDesc` 含 `` `skills/<name>/SKILL.md` `` |
| T-4 | 触发名来自 frontmatter | `usageExamples[0].code === '$' + <SKILL.md 的 name>` |
| T-5 | 分类合法 | 每条 `category` ∈ `skills/config.yaml` 的 categories |
| T-6 | 幂等 | 临时目录连续生成两次，两次文件内容逐字节相同 |
| T-7 | 孤儿清理边界 | 临时树含 `good/`（SKILL.md+SKILL.yaml）、`orphan/`（仅 SKILL.yaml）、`config.yaml`：生成后 `orphan/SKILL.yaml` 被删、`orphan/` 目录仍在、`config.yaml` 与所有 `SKILL.md` 内容不变、`good/SKILL.yaml` 被正确重写 |
| T-8 | 未知技能回退 | 无映射的目录：`category='devtools'`、标签含 `工作流`、`name` 取 frontmatter `name` |

测试定位仓库根：从测试文件所在目录向上查找 `pnpm-workspace.yaml`，不依赖 `process.cwd()`。

---

## 6. 验收标准

| AC | 标准 |
|----|------|
| AC-1 | 根 `pnpm generate:skills` 退出 0，输出 `Generated 7 skill records in skills`，且 `skills/*/SKILL.yaml` 哈希不变 |
| AC-2 | content 包与根 `package.json` 均含 `generate:skills`，根为 `pnpm --filter` 委托 |
| AC-3 | `pnpm test` 全绿，且 content 包测试文件数由 3 增至 4（含 T-1..T-8） |
| AC-4 | 负向对照：手工篡改一条 `SKILL.yaml` 后该测试失败；用 `pnpm generate:skills` 恢复后重新通过 |
| AC-5 | 测试运行前后仓库 `skills/` 所有文件哈希不变 |
| AC-6 | `pnpm typecheck` 通过；`pnpm build` 仍为 9 页 |
| AC-7 | `README.md` 使用 `pnpm generate:skills`，目录表无根 `scripts` 行 |
| AC-8 | 根 `scripts/` 已删除，全仓无 `scripts/generate-real-skill-data` 引用 |

---

## 7. 质量约束

- 类型：content 包公开 API 不变；`.mjs` 不进入 `tsc` 类型检查范围（`tsconfig.include` 仍为 `src/**/*.ts`）。
- 副作用：测试只在 `os.tmpdir()` 下写；仓库内零写入。
- 确定性：生成与测试均不依赖时间、遍历顺序（目录名排序）。
- 命名：`skill-records.mjs` / `generate-skill-records.mjs` / `skill-records.test.mjs`。
- pattern：Level 0 direct code（纯函数 + 一个 CLI 入口）；不引入 runner 抽象、不引入配置外置。
- locality：测试与生成器同目录（同一 owner），不新建测试工具文件。
- 文档：README 命令与根脚本一致。

## 8. Risks

| 风险 | 缓解 |
|------|------|
| 拆分模块改变输出 → 记录漂移 | AC-1 哈希对比 + T-2 漂移测试 + `pnpm build` 页数 |
| 测试意外写仓库 | T-6/T-7 全部用临时目录；AC-5 哈希校验 |
| `.mjs` 测试绕过类型检查 | 被测模块无类型契约需求；行为由 8 个用例锁定 |
| 根 `scripts` 删除后仍有引用 | AC-8 全仓搜索 |
