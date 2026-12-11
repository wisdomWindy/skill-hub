# Source Snapshot：暴露技能统一到根 `skills/`

direct-change 请求，无 PRD。本文件是下游唯一可消费的来源快照。

## 一、Verbatim Source Evidence Index

| ID | 来源 | 原文（逐字） |
|----|------|-------------|
| SRC-1 | 用户指令 | 「D:\study\engineer_knowledge_system\project\real-project\skill-hub\.agents\skills目录中的skill都是暴露出去的skill，不需要放在.agents目录中，_data目录直接更名为skills，这个目录专门放置暴露的skill」 |
| SRC-2 | 用户选项回答 | 「A：内容与元数据同处一个技能文件夹（推荐）」 |
| SRC-2-说明 | 该选项描述 | 「skills/config.yaml + skills/<name>/（SKILL.md 等内容 与 SKILL.yaml 元数据同处）。一个技能一个自包含文件夹，最符合"这个目录专门放暴露的skill"。需改生成器为原地刷新元数据。」 |
| SRC-3 | 用户选项回答 | 「重新生成，站点显示 7 个技能（推荐）」 |
| SRC-3-说明 | 该选项描述 | 「按 7 个技能目录重新生成元数据：站点从 5 条变 7 条，删掉 ai-video 孤儿记录，补上 3 个 prompt skill。属于用户可见的内容变化。」 |

## 二、closed-world allowlist

| 变更项 | 授权来源 |
|--------|---------|
| `.agents/skills/*` → `skills/*` | SRC-1 |
| `_data` 更名为 `skills` | SRC-1 |
| `skills/<name>/` 内内容与 `SKILL.yaml` 同处 | SRC-2 |
| 生成器改为原地刷新元数据 | SRC-2-说明 |
| 站点记录 5 → 7 条 | SRC-3 |
| 移除 `ai-video-production-framework` 记录、新增 3 个 prompt skill 记录 | SRC-3 |
| 安装路径文案 `.agents/skills/<name>` → `skills/<name>` | SRC-1 的直接后果（目录已改名） |

**产品可见内容 delta**：有，且已被 SRC-3 明确授权——技能条目 5 → 7，其中 3 条为新条目。新条目的展示名 / 简述 / 标签文案由框架生成，锚定到各 skill 自身 `description`（见 spec 第 4 节）；分类沿用既有 6 个分类，不新增分类。

## 三、已确认事实（source-backed / code-fact）

| ID | 事实 |
|----|------|
| CF-1 | `.agents/` 当前仅含 `AGENTS.md` 与 `skills/` |
| CF-2 | `.agents/skills/` 下有 7 个技能目录：`ai-image-prompt-framework`(13 files)、`ai-microdrama-prompt-studio`(17)、`ai-music-video-prompt-studio`(9)、`backend-agent-framework`(45)、`frontend-agent-framework`(60)、`novel-agent-framework`(26)、`skill-generator`(2) |
| CF-3 | 这些技能目录内**没有**嵌套 `SKILL.yaml`（`Get-ChildItem -Filter SKILL.yaml` 计数为 0） |
| CF-4 | `_data/config.yaml` 定义 6 个分类：`devtools`(开发工具)、`data`(数据处理)、`devops`、`security`(安全)、`automation`(办公自动化)、`other`(其他) |
| CF-5 | `_data/real-skills/` 有 5 条记录；`ai-video-production-framework` 的源目录已从 `.agents/skills` 删除，属孤儿记录 |
| CF-6 | 现有记录 `installCommand` 为 `本地路径：.agents/skills/<name>`；`category` 为 `devtools`（`novel-agent-framework` 为 `other`） |
| CF-7 | 现有记录 `tags` 为 `本地技能` + `agent` + `工作流`（`novel-agent-framework` 为 `写作`） |
| CF-8 | 生成器 `scripts/generate-real-skill-data.mjs` 读 `.agents/skills/*/SKILL.md`，`rm -rf _data/real-skills` 后整目录重建 |
| CF-9 | 生成器内置 `frameworkLabels` 4 项，未知框架回退为 skill frontmatter 的 `name`，并套用「主控 skill，用于编排本地工作流、维护阶段门禁并路由到子技能」通用文案 |
| CF-10 | 站点读取点仅 2 处：`packages/content/src/config/site-config.ts`（`_data/config.yaml?raw`）与 `packages/content/src/skills/load-skill-records.ts`（`_data/real-skills/**/SKILL.yaml` glob） |
| CF-11 | `turbo.json` 三个任务的 `inputs` 含 `$TURBO_ROOT$/_data/**` |
| CF-12 | `apps/web/src/router/index.test.ts` 不硬编码条数，只比对 published/archived 与路由一致性 |

## 四、source-derived 后果

| ID | 后果 | 推导 |
|----|------|------|
| SD-1 | `SKILL.yaml` 的 `installCommand` 改为 `本地路径：skills/<name>` | SRC-1 目录改名 |
| SD-2 | 记录 `fullDesc` 的来源行改为 `skills/<name>/SKILL.md` | 同上 |
| SD-3 | 生成器改为原地写入 `skills/<name>/SKILL.yaml`，不再整目录重建 | SRC-2 |
| SD-4 | 生成器需清理「目录已无 `SKILL.md` 但留有 `SKILL.yaml`」的孤儿元数据 | 维持「记录与技能一一对应」不变式（SRC-3 的孤儿记录清理诉求） |
| SD-5 | `turbo.json` `inputs` 改为 `$TURBO_ROOT$/skills/**` | CF-11 + 数据目录改名 |
| SD-6 | 内容包两处路径改为 `../../../../skills/...` | CF-10 + SD-5 |
| SD-7 | `load-skill-records.test.ts` 的 glob、key 断言、条数（5→7）、installCommand 断言同步 | 测试适配面，不能作为保留旧路径的依据 |
| SD-8 | `README.md` 的目录表与内容维护说明改写 | doc-implementation parity |
| SD-9 | 删除 `_data/`、`.agents/skills/`（迁移后为空） | SRC-1 |

## 五、技术选择（可逆、非用户可见）

| ID | 选择 | 理由 |
|----|------|------|
| TA-1 | 新技能的展示名 / 简述 / 标签补进生成器映射表，而非落回通用文案 | 通用文案（「主控 skill，用于编排本地工作流…」）与 3 个 prompt 类 skill 的真实用途不符，会在站点上产生错误描述；补映射后文案锚定到各自 `description` |
| TA-2 | 3 个 prompt 类 skill 分类记为 `other` | 与既有先例一致：`novel-agent-framework`（创作类）已记为 `other`，而 `devtools` 留给工程/工作流类技能 |
| TA-3 | 不做 `.agents/skills` → `../skills` 的 symlink 兼容层 | 用户明确「不需要放在 `.agents` 目录中」；兼容层属于未请求的结构，记为后续可选项 |
| TA-4 | 元数据 `version` / `createdAt` / `updatedAt` 沿用生成器现有常量 | 保持生成结果确定性与既有排序语义；本次不是版本发布 |

## 六、missing-source

无。新条目的文案来源为各 skill 的 `description` 字段；分类与标签沿用既有先例，均为可追溯的 source-derived 决策。

## 七、out of scope

不改技能正文；不改站点 UI；不新增分类；不做 symlink 兼容；不修改 `PRD.md`；不处理 `_data/skills` 之外的历史遗留说明。
