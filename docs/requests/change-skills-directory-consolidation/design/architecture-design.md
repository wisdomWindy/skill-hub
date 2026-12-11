# Architecture Design：暴露技能统一到根 `skills/`

- 上游：`spec/spec.md`（approved）、`artifacts/prd-snapshot.md`
- 本文件只决定结构与数据归属，不改写 spec 的行为、字段取值、验收标准与目录合同。

---

## 1. Ownership map

| 资产 | owner | 说明 |
|------|-------|------|
| 暴露技能正文（`SKILL.md`、`subskills/`、`references/`、`agents/`） | `skills/<name>/` | 仓库唯一技能内容来源；人类维护 |
| 站点元数据（`SKILL.yaml`） | `skills/<name>/SKILL.yaml` | **由生成器独占写入**，与应用代码同目录但由脚本维护 |
| 站点配置（`config.yaml`） | `skills/config.yaml` | 人类维护，生成器不得触碰 |
| 技能读取 / 归一 | `packages/content` | 只读消费者 |
| 站点渲染 | `apps/web` | 经 `@skill-hub/content` 只读消费 |
| 元数据生成 | `scripts/generate-real-skill-data.mjs` | 唯一写副作用点 |
| 构建缓存键 | `turbo.json` | 声明 `skills/**` 为跨包输入 |

`skills/` 现在同时是「内容源」与「站点数据源」，两角色由同一目录承担（用户选择的 A 结构）。

---

## 2. 依赖方向矩阵

| from | to | 允许 | 说明 |
|------|----|------|------|
| `apps/web` | `@skill-hub/content` | ✅ | 唯一跨包依赖 |
| `apps/web` | `skills/**` | ❌ | 不得绕过内容包直接读技能数据 |
| `packages/content` | `skills/**` | ✅ | 构建期静态导入（`?raw` / 单层 glob），唯一数据读取点 |
| `scripts/*.mjs` | `skills/**` | ✅ 写 | 仅写 `skills/*/SKILL.yaml` |
| `packages/content` | `apps/web` | ❌ | 禁止反向依赖 |
| 生成器 | `packages/content` / `apps/web` | ❌ | 脚本独立，不 import 应用代码 |

图为 `web → content → skills`，单向；生成器是旁路写入者，不参与运行时依赖。

---

## 3. 数据生命周期

```
skills/<name>/SKILL.md          （人类维护的技能正文）
        │ scripts/generate-real-skill-data.mjs（写 SKILL.yaml，清理孤儿）
        ▼
skills/<name>/SKILL.yaml        （生成产物，提交入库）
        │ import.meta.glob('../../../../skills/*/SKILL.yaml', {eager, ?raw})
        ▼
SkillRecord（DTO）  → toSkillSummary / toSkillDetail（纯函数）
        ▼
SkillSummary / SkillDetail → 路由、列表、详情页
```

`skills/config.yaml` 走同构路径：`?raw` → `SiteConfigRecord` → `loadSiteConfig()`。

**生成与消费同目录**：`SKILL.yaml` 与 `SKILL.md` 并列，但前者是生成物、后者是源文件，两者不互相引用，因此同目录不会形成读写环。

---

## 4. ADR

### ADR-1：元数据与技能内容同目录，但由脚本独占写入

- **问题**：`SKILL.yaml` 放哪里？
- **选择**：`skills/<name>/SKILL.yaml`，生成器独占写。
- **备选**：保留 `skills/.meta/<name>/SKILL.yaml`（分离结构 B，已被用户否定）。
- **为何最小充分**：一个技能一个自包含文件夹，符合「skills 目录专门放暴露技能」的语义；无需额外的映射层或目录同步逻辑。
- **代价**：同一目录混有「人写」与「生成」文件；通过「生成器只写 `SKILL.yaml`、只删孤儿 `SKILL.yaml`」的硬约束隔离职责，并在 README 标注。
- **验证**：AC-2、AC-6（幂等且不触碰内容文件）。

### ADR-2：生成器改为原地刷新 + 孤儿清理，不再整目录重建

- **问题**：旧实现 `rm -rf _data/real-skills` 后重建；新结构下 `skills/` 装的是不可再生的技能内容，整目录重建不可接受。
- **选择**：按「有 `SKILL.md` 的目录」写 `SKILL.yaml`；随后删除「有 `SKILL.yaml` 无 `SKILL.md`」的孤儿元数据。
- **为何最小充分**：两条规则即可维持「记录 ⇔ 技能目录」一一对应不变式，且绝不触碰内容。
- **扩展缝**：不引入配置文件清单、不引入 ignore 列表——技能目录的存在与否就是唯一判据。

### ADR-3：展示映射收敛为单张表

- **问题**：现有生成器用 6 个分散函数（`resolveDisplayName` / `resolveCategory` / `resolveShortDesc` / `resolveTags`）按目录名分支，新增 3 个技能会继续膨胀。
- **选择**：收敛为一张 `skillPresentations` 表（目录名 → { displayName, shortDesc, category, tag }），保留一个未知目录回退分支。
- **为何最小充分**：数据驱动 + 单点扩展；既有 4 条的取值逐字写入表内，保证 AC-4 文案不漂移。
- **被拒绝的候选**：不为「未来更复杂的分类体系」引入配置外置 / JSON 清单 / 策略对象——当前唯一调用方在同一文件内。

### ADR-4：单层 glob 而非递归

- **选择**：`skills/*/SKILL.yaml`。
- **理由**：技能树内含 `subskills/`，递归 glob 会把子技能元数据（未来若出现）误当作站点条目；单层 glob 让「一条记录 = 一个顶层技能」在路径层面表达。

---

## 5. 迁移与清理

| 步骤 | 动作 | 清理触发 |
|------|------|---------|
| 目录迁移 | `git mv` 7 个技能目录 + `config.yaml` | 迁移后 `_data/`、`.agents/skills/` 必须为空并删除 |
| 元数据重生成 | 备份旧 5 条 → 运行新生成器 → 逐字段 diff | AC-4 通过后删除备份 |
| 路径更新 | 内容包 2 处 + 测试 3 处 + 夹具 1 处 + turbo inputs | 全仓 `_data` 命中仅允许出现在 `docs/requests/**` 历史工件 |
| 文档 | README 目录表 + 内容维护节 | AC-10 |

**回滚面**：纯目录移动 + 配置重写，`git checkout` 即可回退；无数据删除（技能内容全部 `git mv` 保留）。

---

## 6. 复杂度预算

| 项 | 上限 | 实际 |
|----|------|------|
| 新增目录 | 1 | `skills/`（由 `_data` 改名而来，净增 0） |
| 新增源码文件 | 0 | 无 |
| 新增公开 API | 0 | 无 |
| 生成器函数数 | 不增 | 4 个 resolve 函数收敛为 1 张表 + 1 个回退 |
| 直接子目录层级 | 1 | `skills/<name>/`（不再有 `real-skills/` 中间层） |

## 7. 风险与未决

| 风险 | 处置 |
|------|------|
| 同目录「人写 / 生成」混放 | ADR-1 硬约束 + README 标注 + AC-6 验证 |
| 生成器重构导致既有文案漂移 | AC-4 逐字段 diff |
| `.agents/skills` 移除导致 agent 发现失效 | 已记录（clarifications Q6），按用户指令执行 |

未决问题：无。
