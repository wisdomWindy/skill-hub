# Plan：暴露技能统一到根 `skills/`

- 上游：`spec/spec.md`（approved）、`design/architecture-design.md`
- 串行执行 T1→T7；T2 与 T3/T4 可并行编辑，但 T5 必须在 T1/T2 完成后执行

---

## 0. 任务概览

| ID | 任务 | 依赖 | 验收 |
|----|------|------|------|
| T1 | 目录重组（`_data` + `.agents/skills` → `skills/`） | — | AC-1 |
| T2 | 重写生成器（原地写入 + 孤儿清理 + 映射表） | T1 | AC-5、AC-6 |
| T3 | 内容包路径与测试同步 | T1 | AC-7 |
| T4 | `turbo.json` 缓存输入改 `skills/**` | T1 | AC-9 |
| T5 | 重新生成 7 条记录 + 既有文案 diff | T2 | AC-2、AC-3、AC-4 |
| T6 | README 同步 | T1 | AC-10 |
| T7 | 全量验证与残留清理 | T2-T6 | AC-1..AC-10 |

---

## T1 目录重组

**目标**：`skills/` 成为唯一暴露技能目录。

**步骤**

1. 备份旧元数据：`_data/real-skills/*/SKILL.yaml` → 仓库外临时目录（供 T5 diff）。
2. `git mv _data/config.yaml skills/config.yaml`（需先建 `skills/`）。
3. 对 7 个目录逐个：`git mv .agents/skills/<name> skills/<name>`。
4. 删除空的 `_data/skills/`、`_data/real-skills/`、`_data/`、`.agents/skills/`。
5. 确认 `.agents/` 仅剩 `AGENTS.md`。

**禁止**：改动任何 `SKILL.md` / `references/` / `subskills/` 内容；用 `Remove-Item` 删除非空技能目录。

**验证**：`skills/` = `config.yaml` + 7 个目录；`_data`、`.agents/skills` 不存在。

```mermaid
flowchart LR
  A[开始] --> B[备份旧 SKILL.yaml]
  B --> C[建 skills/ 并迁 config.yaml]
  C --> D[git mv 7 个技能目录]
  D --> E[删除空 _data 与 .agents/skills]
  E --> F{仍有 _data 或 .agents/skills?}
  F -->|是| G[排查残留] --> E
  F -->|否| H[成功出口]
```

---

## T2 重写生成器

**目标**：生成器适配新结构，且既有文案零漂移。

**范围**：`scripts/generate-real-skill-data.mjs` 重写。

**合同（spec 第 4、5 节）**

1. `repoRoot = path.resolve(dirname(fileURLToPath(import.meta.url)), '..')`；`skillsRoot = path.join(repoRoot, 'skills')`。
2. 输入：`skills/` 直接子目录中存在 `SKILL.md` 者，按名称排序。
3. 映射表 `skillPresentations`：7 个条目（含 `ai-video-production-framework` 以外的全部），取值逐字来自 spec 4.2。
4. 未知目录回退：`displayName = frontmatter name`；`shortDesc = '<name> 主控 skill，用于编排本地工作流、维护阶段门禁并路由到子技能。'`；`category = 'devtools'`；`tag = '工作流'`。
5. 输出：`skills/<dir>/SKILL.yaml`，字段与 spec 第 4 节逐项一致。
6. 孤儿清理：删除 `skills/*/SKILL.yaml` 中同级无 `SKILL.md` 者。
7. 不写、不删：`skills/config.yaml`、任何非 `SKILL.yaml` 文件。
8. 幂等、确定性；汇总输出 `Generated <n> skill records in skills`。

**禁止**：`rm -rf skills`；写入 `subskills/` 等深层目录；引入配置文件清单。

**验证**：T5 的 diff 与幂等检查。

```mermaid
flowchart TD
  A[开始] --> B[解析 repoRoot / skillsRoot]
  B --> C[遍历 skills/ 直接子目录]
  C --> D{有 SKILL.md?}
  D -->|是| E[按映射表生成记录]
  E --> F[写 skills/name/SKILL.yaml]
  D -->|否| G[跳过]
  F --> H[孤儿清理: SKILL.yaml 无 SKILL.md 则删]
  G --> H
  H --> I[输出汇总]
  I --> J[成功出口]
```

---

## T3 内容包路径与测试

| 文件 | 改动 |
|------|------|
| `packages/content/src/config/site-config.ts` | `'../../../../_data/config.yaml?raw'` → `'../../../../skills/config.yaml?raw'` |
| `packages/content/src/skills/load-skill-records.ts` | glob → `'../../../../skills/*/SKILL.yaml'` |
| `packages/content/src/skills/load-skill-records.test.ts` | glob 同步；`topLevelSkillCount` 5 → 7；key 断言前缀 → `../../../../skills/`；`installCommand` 断言 → `本地路径：skills/frontend-agent-framework`；新增 7 个 id 集合断言 |
| `packages/content/src/adapters/skill-adapter.test.ts` | 夹具 `installCommand` 文案改为 `本地路径：skills/agent-test-skill.yaml` 风格（仅文案，不影响断言） |

**禁止**：改任何函数签名、归一逻辑、`id` 规则。

```mermaid
flowchart LR
  A[开始] --> B[改 site-config 路径]
  B --> C[改 loader glob]
  C --> D[改测试断言与条数]
  D --> E[改适配器夹具文案]
  E --> F{全仓 _data 命中仅 docs?}
  F -->|否| B
  F -->|是| G[成功出口]
```

---

## T4 缓存输入

`turbo.json` 三个任务的 `inputs`：`$TURBO_ROOT$/_data/**` → `$TURBO_ROOT$/skills/**`。

**验证**：改 `skills/<name>/SKILL.yaml` 触发 cache miss（T7）。

```mermaid
flowchart LR
  A[开始] --> B[替换 3 处 inputs]
  B --> C{JSON 可解析且为 3 处?}
  C -->|否| B
  C -->|是| D[成功出口]
```

---

## T5 重生成与 diff

1. 运行 `node scripts/generate-real-skill-data.mjs`。
2. 对 4 个既有条目（backend / frontend / novel / skill-generator）逐字段比对备份：
   - 必须一致：`id`、`name`、`category`、`version`、`shortDesc`、`usageExamples`、`tags`、`status`、`installCount`、`createdAt`、`updatedAt`
   - 允许变化：`installCommand`、`fullDesc` 的来源路径行
3. 确认 `ai-video-production-framework` 记录不存在。
4. 确认新增 3 条记录的字段与 spec 4.2 一致。
5. 再运行一次生成器，确认两次输出一致（幂等）。

**失败处理**：文案漂移 → 回 T2 修映射表；条数不符 → 回 T1 查目录。

```mermaid
flowchart TD
  A[开始] --> B[运行生成器]
  B --> C[逐字段 diff 4 条既有记录]
  C --> D{仅路径行不同?}
  D -->|否| E[回 T2 修映射] --> B
  D -->|是| F[校验 3 条新记录字段]
  F --> G[再跑一次比对幂等]
  G --> H{两次输出一致?}
  H -->|否| E
  H -->|是| I[成功出口]
```

---

## T6 README

| 位置 | 改动 |
|------|------|
| Repository Layout 表 | 删除 `_data` 行与 `.agents/skills` 行；新增 `skills/`（暴露技能正文 + `config.yaml` + 生成的 `SKILL.yaml`）与 `.agents/`（工作流宪法） |
| Content Maintenance | `skills/config.yaml`；`skills/<name>/SKILL.yaml` 由脚本生成、不手工编辑；新增技能 = 新建 `skills/<name>/SKILL.md` 后运行生成脚本 |

**验证**：README 无 `_data`、无 `.agents/skills`。

```mermaid
flowchart LR
  A[开始] --> B[改目录表]
  B --> C[改内容维护节]
  C --> D{README 仍提 _data/.agents/skills?}
  D -->|是| B
  D -->|否| E[成功出口]
```

---

## T7 全量验证

顺序固定：`pnpm install`（幂等）→ `pnpm typecheck` → `pnpm test` → `pnpm build` → 产物页数与 id 校验 → 缓存 miss 实测 → 残留搜索 → `git status` 范围复核。

**失败回流**：路径类 → T1/T3；文案类 → T2；缓存 → T4；文档 → T6。

```mermaid
flowchart LR
  A[开始] --> B[install]
  B --> C[typecheck]
  C --> D[test]
  D --> E[build + 9 页校验]
  E --> F[缓存 miss 实测]
  F --> G[残留与 diff 范围复核]
  G --> H{全部 AC 通过?}
  H -->|否| I[分类回流 T1-T6] --> B
  H -->|是| J[写 verification / review]
```

---

## 测试与验证策略

| 层 | 手段 | 覆盖 |
|----|------|------|
| 数据 | 生成器输出 diff | 既有文案不漂移、新条目字段正确、孤儿清理 |
| 类型 | `pnpm typecheck` | 路径与 glob 类型可用 |
| 行为 | `pnpm test` | 记录数 7、id 集合、分类对齐、安装路径 |
| 构建 | `pnpm build` | 9 页静态产出、详情页与记录一致 |
| 缓存 | cache miss 实测 | `skills/**` 进入缓存键 |
| 文档 | 文本搜索 | 无 `_data` / `.agents/skills` 失效引用 |

## 回滚

`git reset --hard` + `git checkout` 可完整回退；技能内容全程 `git mv`，无删除。

## Self-healing

`execute → verify → review → owning stage → execute`，上限 7 次；文案漂移与条数不符必须在 T2/T1 修复后再进入验证。
