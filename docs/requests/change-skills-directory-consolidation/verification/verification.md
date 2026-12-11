# Verification：暴露技能统一到根 `skills/`

- 验证对象：`spec/spec.md` AC-1..AC-10
- 环境：Windows / Node v26.13.1 / pnpm 11.28.5 / turbo 2.11.14

---

## 1. 验收标准逐项

| AC | 标准 | 验证方式 | 结果 | 证据 |
|----|------|---------|------|------|
| AC-1 | `skills/` 含 `config.yaml` + 7 技能目录；`_data/`、`.agents/skills/` 不存在 | 目录检查 | **pass** | `skills/` = `config.yaml` + 7 目录；`_data exists: False`；`.agents/skills exists: False`；`.agents/` 仅 `AGENTS.md` |
| AC-2 | 7 个技能目录各自同时有 `SKILL.md` 与 `SKILL.yaml`；0 个孤儿元数据 | 文件检查 | **pass** | `dirs: 7`，`dirs missing SKILL.yaml: none`；`dirs without SKILL.md: 0`；`skills/*/SKILL.yaml` 计数 7 |
| AC-3 | 7 条记录 id 集合与 spec 4.3 一致；`agent-ai-video-production-framework` 不存在 | 测试 + 文件检查 | **pass** | `load-skill-records.test.ts` 断言 `records.map(id).sort()` 等于同一 7 元组且通过；`skills/ai-video-production-framework/SKILL.yaml` 不存在 |
| AC-4 | 既有 4 条文案逐字保持，仅路径行变化 | 逐字段 diff（备份 vs 新生成，归一化 `.agents/skills/`→`skills/`） | **pass** | 4 条全部 `IDENTICAL (except paths)`：`backend-agent-framework`、`frontend-agent-framework`、`novel-agent-framework`、`skill-generator` |
| AC-5 | 全部 `installCommand` 为 `本地路径：skills/<dir>` | 测试断言 | **pass** | 测试断言 `records.every(r => r.installCommand.startsWith('本地路径：skills/'))` 通过；渲染产物实测含 `本地路径：skills/skill-generator` |
| AC-6 | 生成器幂等；不修改技能内容与 `config.yaml` | 实跑 + 哈希 | **pass** | 连续两次运行 7 个 `SKILL.yaml` SHA256 全同；173 个技能内容文件哈希 `changed: 0`；`skills/config.yaml` 与迁移前备份哈希一致 |
| AC-7 | `pnpm typecheck` 与 `pnpm test` 通过 | 实跑 turbo | **pass** | typecheck `Tasks: 2 successful`；test `@skill-hub/content` 3 文件 / 7 用例、`@skill-hub/web` 4 文件 / 12 用例，合计 7 文件 / 19 用例 0 失败 |
| AC-8 | `pnpm build` 通过，产物 9 页，详情页 ID 与记录一致 | 实跑 + 产物清单 | **pass** | `[vite-ssg] Rendering Pages... (9)`；产物 = `index.html` + `skills.html` + 7 个 `skills/agent-*.html`，与 7 条记录 id 一一对应；共 12 个文件 |
| AC-9 | `turbo.json` inputs 指向 `skills/**` 且能失效缓存；全仓无失效 `_data` / `.agents/skills` 引用 | 配置检查 + 实测 + 搜索 | **pass** | 3 个任务 `inputs` 均含 `$TURBO_ROOT$/skills/**`；追加一个换行到 `SKILL.yaml` 后 build `cache miss`，重生成后 `cache hit`；代码/文档中 0 命中（仅 2 处命中位于 `skills/skill-generator/SKILL.md` 正文，见第 4 节） |
| AC-10 | `README.md` 与新结构一致 | 文本搜索 + 人工对照 | **pass** | README 中 `_data` / `.agents/skills` 命中为 `none`；目录表、缓存说明、内容维护节均按新结构重写 |

## 2. 附加验证

### 2.1 站点点位

| 项 | 迁移前 | 迁移后 |
|----|--------|--------|
| 技能条目 | 5 | 7 |
| 静态页数 | 7 | 9 |
| 详情页 | 5 | 7 |
| 列表页卡片 | 5 | 7（`skills.html` 匹配到 7 个技能 id） |
| 条目分类分布 | devtools 4 / other 1 | devtools 3 / other 4 |

### 2.2 生成器行为

| 行为 | 期望 | 实测 |
|------|------|------|
| 写入位置 | `skills/<name>/SKILL.yaml` | 7 个，位置正确 |
| 孤儿清理 | 删除无 `SKILL.md` 的 `SKILL.yaml` | `ai-video-production-framework` 记录已消失 |
| 内容文件安全 | 不修改任何非 `SKILL.yaml` 文件 | 173 个文件哈希全同 |
| `config.yaml` | 不写不删 | 哈希与迁移前一致 |
| 幂等 | 两次输出一致 | 通过 |
| 汇总输出 | `Generated 7 skill records in skills` | 一致 |

## 3. 反向 source-grounding 审计

| 变更 | 产品可见 | 授权 |
|------|---------|------|
| 目录重组（7 技能 + config） | 否（正文未改） | SRC-1 |
| 生成器重写 | 否 | SRC-2 |
| 3 条新记录（展示名 / 简述 / 标签 / 分类） | **是** | SRC-3 授权新增条目；文案来源为各 skill `description`（TA-1） |
| `ai-video-production-framework` 记录删除 | **是** | SRC-3 |
| `installCommand` 文案变化 | **是** | SRC-1 的直接后果（SD-1） |
| 既有 4 条 `name`/`shortDesc`/`tags`/`category` | 未变 | AC-4 已验证 |

结论：`source grounding compliance: pass`。

## 4. 记录在案的例外

| 项 | 说明 | 判定 |
|----|------|------|
| `skills/skill-generator/SKILL.md` 第 15、30 行提到 `.agents/skills/` | 属该 skill 对**使用者仓库**的默认建议路径，不是本仓库实现引用；spec 明确不改技能正文 | 非残留，接受 |
| `PRD.md` 仍写 `_data/config.yaml`、`_data/skills/` | 冻结需求快照，Q9 已决定不同步 | 非残留，接受 |

## 5. self-healing 评估

| 项 | 结果 |
|----|------|
| 迭代次数 | 1（上限 7） |
| 未闭环 blocker | 0 |
| 缺陷回流 | 无仓库缺陷；3 项执行脚本注记（备份覆盖、PowerShell `Split`、中文 `Select-String`）已在 changelog 记录并当轮修正 |
| self-healing loop compliance | **pass** |

## 6. 结论

**AC-1..AC-10 全部 pass。** 可进入 review。

## 7. 测量维度说明

| 已测量 | 未测量 |
|--------|--------|
| 目录存在性、记录条数、id 集合 | 技能正文内容哈希的跨版本历史对比（仅本次运行前后对比） |
| 4 条既有记录逐字段 diff | 页面视觉回归（无 UI 改动，未做截图对比） |
| 测试与类型检查退出码 | 真实 GitHub Actions 执行 |
| 构建页数、详情页 id、列表卡片数 | turbo 远程缓存 |
| 生成器幂等与写入边界 | 生成器在极端目录名（含空格 / 非 ASCII）下的行为 |
