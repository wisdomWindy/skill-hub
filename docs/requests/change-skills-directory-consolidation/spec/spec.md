# Spec：暴露技能统一到根 `skills/` 目录

- 请求：`change-skills-directory-consolidation`
- speed_profile：S2 scoped
- 交付单元：请求级（非拆分）
- 产品可见 delta：技能条目 5 → 7（已由 SRC-3 授权）

---

## 1. 目标与范围

### 1.1 范围内

| ID | 内容 |
|----|------|
| IN-1 | `.agents/skills/*`（7 个技能）→ `skills/<name>/` |
| IN-2 | `_data/config.yaml` → `skills/config.yaml`；`_data/` 整体消失 |
| IN-3 | `.agents/skills/` 移除；`.agents/` 只留 `AGENTS.md` |
| IN-4 | 生成器改为「读 `skills/*/SKILL.md` → 原地写 `skills/<name>/SKILL.yaml`」，并清理孤儿元数据 |
| IN-5 | 生成器补齐 7 个技能的展示映射（展示名 / 简述 / 分类 / 标签） |
| IN-6 | 内容包两处数据路径改为 `skills/` |
| IN-7 | `turbo.json` 跨包 `inputs` 改为 `$TURBO_ROOT$/skills/**` |
| IN-8 | 内容测试与适配器测试夹具同步 |
| IN-9 | `README.md` 目录与内容维护说明改写 |
| IN-10 | 重新生成 7 条记录 |

### 1.2 范围外

不改技能正文；不改站点页面 / 组件 / 路由 / 样式 / 交互；不新增分类；不做 `.agents/skills` symlink 兼容；不修改 `PRD.md`；不重构 `packages/content` 其它逻辑。

---

## 2. Source grounding mapping

| 合同项 | 标签 | 引用 |
|--------|------|------|
| 技能移出 `.agents` | source-backed | SRC-1 |
| `_data` 更名 `skills` | source-backed | SRC-1 |
| 内容 + 元数据同处 | confirmed-decision | SRC-2 |
| 记录重生成、5 → 7 | confirmed-decision | SRC-3 |
| 安装路径改为 `skills/<name>` | source-derived | SD-1 |
| 分类 / 标签取值 | source-derived | TA-2、CF-4、CF-6、CF-7 |
| 新条目文案 | source-backed（各 skill `description`） | TA-1 |

---

## 3. 目录合同

```
skill-hub/
├── .agents/
│   └── AGENTS.md                      # 仅保留工作流宪法
├── skills/                            # 唯一「暴露技能」目录
│   ├── config.yaml                    # 原 _data/config.yaml，内容不变
│   ├── ai-image-prompt-framework/
│   │   ├── SKILL.md                   # 技能正文（原样迁移）
│   │   ├── …（agents/ references/ 等原样）
│   │   └── SKILL.yaml                 # 生成：站点元数据
│   ├── ai-microdrama-prompt-studio/
│   ├── ai-music-video-prompt-studio/
│   ├── backend-agent-framework/
│   ├── frontend-agent-framework/
│   ├── novel-agent-framework/
│   └── skill-generator/
```

不存在：`_data/`、`.agents/skills/`、`_data/skills/`、`_data/real-skills/`。

---

## 4. 记录合同（function-complete）

每个 `skills/<dir>/SKILL.yaml` 必须且只能包含以下字段，取值规则如下。

| 字段 | 规则 |
|------|------|
| `id` | `agent-<dir>` |
| `name` | 展示名，来自第 4.2 节映射表 |
| `category` | 来自映射表；必须是 `skills/config.yaml` 的 6 个 key 之一 |
| `version` | `"v1.0.0"`（沿用生成器常量） |
| `shortDesc` | 来自映射表 |
| `fullDesc` | `## <name>` + 空行 + `shortDesc` + `## 来源` + `该条目来自仓库本地 skill 文件：` + 反引号包住 `skills/<dir>/SKILL.md` + `## 使用提示` + `在 Codex 中可通过 ` + 反引号包住 `$<frontmatter name>` + ` 或对应工作流触发该 skill。` |
| `installCommand` | `本地路径：skills/<dir>` |
| `usageExamples` | 1 条：`title: "在 Codex 中触发"`，`code: "$<frontmatter name>"` |
| `tags` | 固定 `"本地技能"`、`"agent"` + 映射表标签 |
| `status` | `"published"` |
| `installCount` | `0` |
| `createdAt` / `updatedAt` | `"2026-07-08T00:00:00.000Z"`（沿用常量） |

### 4.1 现有 4 条条目的文案必须逐字保持

以下条目的 `name` / `shortDesc` / `category` / `tags` / `version` / 日期必须与迁移前**完全一致**，只允许 `installCommand` 与 `fullDesc` 中的来源路径随目录改名而变化：

`backend-agent-framework`、`frontend-agent-framework`、`novel-agent-framework`、`skill-generator`。

### 4.2 映射表（生成器唯一事实源）

| dir | name | shortDesc | category | 附加 tag |
|-----|------|-----------|----------|---------|
| `ai-image-prompt-framework` | AI 图像提示词框架 | 把一句模糊的出图想法整理成可直接粘贴的图像提示词，并按主体类型给出参数、变体与失败兜底。 | `other` | 创作 |
| `ai-microdrama-prompt-studio` | AI 漫剧提示词工作室 | 从开场到自然的收尾，产出可直接执行的 AI 漫剧图像、音乐与分集视频提示词包。 | `other` | 创作 |
| `ai-music-video-prompt-studio` | AI 音乐视频提示词工作室 | 根据一首歌的歌词与情绪，产出与歌曲时长对齐的分镜、参考图与参考视频提示词。 | `other` | 创作 |
| `ai-video-production-framework` | （无需生成，源目录已不存在） | — | — | — |
| `backend-agent-framework` | 后端智能体框架 | 后端智能体框架主控 skill，用于编排本地工作流、维护阶段门禁并路由到子技能。 | `devtools` | 工作流 |
| `frontend-agent-framework` | 前端智能体框架 | 前端智能体框架主控 skill，用于编排本地工作流、维护阶段门禁并路由到子技能。 | `devtools` | 工作流 |
| `novel-agent-framework` | 小说智能体框架 | 小说智能体框架主控 skill，用于编排本地工作流、维护阶段门禁并路由到子技能。 | `other` | 写作 |
| `skill-generator` | Skill 生成器 | 把可重复流程、检查清单或需求草案沉淀为可复用的本地 Codex skill。 | `devtools` | 工作流 |

> 第 4.2 节中 4 个既有条目的 `shortDesc` 文本即迁移前生成器输出值，必须逐字复现（见 4.1）。

**未知目录回退规则**：展示名取 frontmatter `name`；`shortDesc` 为 `<展示名> 主控 skill，用于编排本地工作流、维护阶段门禁并路由到子技能。`；`category = devtools`；附加 tag `工作流`。

### 4.3 运行结果

生成后 `skills/*/SKILL.yaml` 恰好 7 个，`id` 集合为：

```
agent-ai-image-prompt-framework
agent-ai-microdrama-prompt-studio
agent-ai-music-video-prompt-studio
agent-backend-agent-framework
agent-frontend-agent-framework
agent-novel-agent-framework
agent-skill-generator
```

`agent-ai-video-production-framework` 必须不存在。

---

## 5. 生成器行为合同

1. 输入：仓库根 `skills/` 下的直接子目录（不含 `config.yaml`）。
2. 仅当子目录存在 `SKILL.md` 时生成该目录的 `SKILL.yaml`。
3. 写入位置：`skills/<dir>/SKILL.yaml`（原地，不重建 `skills/`）。
4. **孤儿清理**：遍历 `skills/*/SKILL.yaml`，若同级不存在 `SKILL.md`，删除该 `SKILL.yaml`。
5. **禁止**删除或改写任何技能内容文件（`SKILL.md`、`agents/`、`references/`、`subskills/` 等），**禁止**删除或改写 `skills/config.yaml`。
6. 幂等：连续运行两次，输出文件内容完全一致。
7. 输出一行汇总：`Generated <n> skill records in skills`。
8. 脚本读写路径均以仓库根为基准解析（`repoRoot = <repo>/`，`skillsRoot = <repo>/skills`），不依赖 `process.cwd()`。

---

## 6. 数据访问合同

| 读取点 | 新路径（相对源文件） |
|--------|---------------------|
| `packages/content/src/config/site-config.ts` | `../../../../skills/config.yaml?raw` |
| `packages/content/src/skills/load-skill-records.ts` | glob `../../../../skills/*/SKILL.yaml` |
| `packages/content/src/skills/load-skill-records.test.ts` | 同上；key 断言前缀 `../../../../skills/` |

`skills/*/SKILL.yaml` 为单层 glob：不得匹配技能目录内部更深层的文件（当前技能树内无嵌套 `SKILL.yaml`，CF-3）。

---

## 7. 缓存输入合同

`turbo.json` 的 `build` / `typecheck` / `test` 三个任务 `inputs` 中，`$TURBO_ROOT$/_data/**` 替换为 `$TURBO_ROOT$/skills/**`；其余不变（`$TURBO_DEFAULT$`、`$TURBO_ROOT$/packages/content/src/**`）。

---

## 8. 边界与异常

| 场景 | 要求行为 |
|------|---------|
| 技能目录缺 `SKILL.md` | 不生成记录；若已有 `SKILL.yaml` 则删除 |
| 技能目录内存在更深层 `SKILL.yaml` | 站点 glob 不读取；生成器不写入 |
| 生成器重复运行 | 输出稳定（幂等），无重复条目 |
| `skills/config.yaml` 被误当作技能目录 | 生成器跳过非目录，且不得写入/删除它 |
| 迁移后 `_data` 仍有残留文件 | 视为迁移未完成，必须清理 |
| 记录 `category` 不在配置分类内 | 视为失败（既有内容测试会捕获） |

---

## 9. 验收标准

| AC | 标准 |
|----|------|
| AC-1 | `skills/` 含 `config.yaml` + 7 个技能目录；`_data/`、`.agents/skills/` 不存在 |
| AC-2 | 7 个技能目录内各自同时存在 `SKILL.md` 与 `SKILL.yaml`；另有 0 个 `skills/*/SKILL.yaml` 缺 `SKILL.md` |
| AC-3 | 7 条记录 `id` 集合与 4.3 完全一致；`agent-ai-video-production-framework` 不存在 |
| AC-4 | 4 个既有条目的 `name`/`shortDesc`/`category`/`tags`/`version`/日期与迁移前逐字节一致（仅 `installCommand` 与 `fullDesc` 路径行变化） |
| AC-5 | 全部 `installCommand` 为 `本地路径：skills/<dir>` |
| AC-6 | 生成器幂等：连续运行两次输出一致；且不修改任何技能内容与 `config.yaml` |
| AC-7 | `pnpm test`（7 文件 / 用例数随新记录变化）与 `pnpm typecheck` 通过 |
| AC-8 | `pnpm build` 通过，产物 9 页（首页 + 列表 + 7 详情），详情页 ID 与记录一致 |
| AC-9 | `turbo.json` `inputs` 指向 `skills/**`，改元数据能失效缓存；全仓无 `_data`、`.agents/skills` 的失效引用 |
| AC-10 | `README.md` 目录表与内容维护说明与新结构一致 |

---

## 10. 质量约束

- **类型**：`SkillRecord` / `SkillSummary` / `SkillDetail` 全部不变；不新增类型。
- **功能边界**：`packages/content` 只改路径字符串与测试断言，不改函数签名与归一逻辑。
- **副作用**：生成器是唯一写副作用点；只写 `skills/*/SKILL.yaml`。
- **幂等与确定性**：生成结果不依赖时间、不依赖目录遍历顺序（排序后输出）。
- **命名**：不改任何现有符号名。
- **pattern decision**：Level 0 direct code（路径与配置变更 + 在一个既有脚本内把散落的映射函数收敛为一张映射表）。被拒绝候选：不引入 adapter/registry 读取目录、不为「未来的分类体系」造抽象。
- **locality**：不新增 helper 文件；映射表留在生成器内（唯一调用方）。
- **文档一致性**：README 与生成器不得再出现 `_data` 或 `.agents/skills`。
- **迁移安全**：目录迁移用 `git mv`；删除 `_data` 前确认 `config.yaml` 已迁出、`real-skills` 仅含待重生成的元数据。

---

## 11. Risks

| 风险 | 影响 | 缓解 |
|------|------|------|
| 生成器重构导致既有 4 条文案漂移 | 站点文案变化（未授权） | 迁移前备份旧记录，重生成后逐字段 diff，仅允许两处路径差异（AC-4） |
| 原地生成误删技能内容 | 不可逆数据丢失 | 生成器只写 `SKILL.yaml`、只删孤儿 `SKILL.yaml`；先 dry 检查再运行 |
| 嵌套 `SKILL.yaml` 被 glob 吞入 | 站点出现子技能条目 | 单层 glob `skills/*/SKILL.yaml`；生成器只写顶层 |
| `.agents/skills` 移除后 agent 本地技能发现失效 | 仓库内 agent 工作流技能不可自动加载 | 用户已明确要求；本文档第 7 节记录后果，不自行加 symlink |
| turbo 缓存未覆盖新目录名 | 产物陈旧 | `inputs` 改 `skills/**` 并实测 cache miss |
