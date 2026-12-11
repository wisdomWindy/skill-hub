# 请求：暴露技能统一到根 `skills/` 目录

## 一、请求来源

| 项目 | 内容 |
|------|------|
| 请求类型 | direct-change（用户直接变更指令，无 PRD） |
| 用户原话 | 「`.agents\skills` 目录中的 skill 都是暴露出去的 skill，不需要放在 `.agents` 目录中，`_data` 目录直接更名为 `skills`，这个目录专门放置暴露的 skill」 |
| 澄清确认 1 | 目录结构采用 **A：内容与元数据同处一个技能文件夹**（`skills/<name>/SKILL.md` 与 `skills/<name>/SKILL.yaml` 并存） |
| 澄清确认 2 | **重新生成站点记录**：站点从 5 条变 7 条，移除 `ai-video-production-framework` 孤儿记录，补上 3 个 prompt 类 skill |
| 创建日期 | 2026-12-11 |
| speed_profile | S2 scoped（跨包数据路径 + 内容目录重组 + 生成器语义变化） |

## 二、目标（goal contract）

1. 仓库根新增唯一「暴露技能」目录 `skills/`，取代 `_data/`。
2. `.agents/skills/` 下 7 个技能整体迁入 `skills/<name>/`，技能内容与元数据 `SKILL.yaml` 同处一个文件夹。
3. `.agents/` 只保留 `AGENTS.md`；`_data/` 目录消失。
4. 内容生成器改为在 `skills/` 内原地刷新每个技能的 `SKILL.yaml`，并维护「记录与技能目录一一对应」的不变式。
5. 站点按 7 个技能重新生成记录。

## 三、done signal（可观察完成条件）

| # | 完成信号 | 观察方式 |
|---|---------|---------|
| D1 | `skills/config.yaml` + `skills/<name>/` ×7 存在；`_data/` 与 `.agents/skills/` 不存在 | 目录检查 |
| D2 | 每个技能文件夹内同时有 `SKILL.md` 与 `SKILL.yaml` | 文件检查 |
| D3 | 7 条记录，id 集合 = 7 个技能；`ai-video-production-framework` 记录消失 | 生成脚本输出 + 测试 |
| D4 | 站点展示的安装路径为 `本地路径：skills/<name>` | `SKILL.yaml` 内容 |
| D5 | `pnpm test` / `pnpm typecheck` / `pnpm build` 全绿 | 命令退出码 |
| D6 | 构建产出 9 页（首页 + 列表 + 7 详情） | `apps/web/dist` 清单 |
| D7 | turbo `inputs` 指向 `skills/**`，改技能元数据或内容能失效缓存 | 实测 cache miss |
| D8 | `README.md` 与生成器不含 `_data` 或 `.agents/skills` 的失效描述 | 全仓搜索 |

## 四、触发条件

用户确认：暴露技能不应隐藏在 `.agents` 下，且 `_data` 应更名为语义更准确的 `skills`。

## 五、最小上下文

| 来源 | 用途 |
|------|------|
| `.agents/skills/**`（7 个技能，0 个嵌套 `SKILL.yaml`） | 待迁移的技能内容 |
| `_data/config.yaml`、`_data/real-skills/*/SKILL.yaml` | 站点配置与元数据基线与现有文案风格 |
| `packages/content/src/{config/site-config.ts,skills/load-skill-records.ts}` | 唯一数据读取点 |
| `scripts/generate-real-skill-data.mjs` | 元数据生成器 |
| `turbo.json` | 跨包缓存输入 |
| `README.md` | 实现文档 |
| `apps/web/src/router/index.test.ts` | 路由与记录一致性测试（无硬编码条数） |

## 六、人工交接点

| 交接点 | 状态 |
|--------|------|
| 目录内部结构（A/B/C） | 已确认 A |
| 站点记录是否重生成 | 已确认重生成（7 条） |
| 新技能的展示名 / 简述 / 分类 / 标签 | 框架决策，来源锚定到各 skill 的 `description` 与既有分类先例，记录于 spec |
| `PRD.md` 是否同步 | 不同步（冻结需求快照，既有偏差另行处理） |

## 七、已知后果（用户已选择，记录在案）

`.agents/skills/` 被移除后，仓库内 agent 对 `frontend-agent-framework` 等技能的本地自动发现路径消失（该目录是 agent 技能发现目录）。本请求按用户明确指令执行，不自行增加 symlink 兼容层；如需恢复发现能力，可由用户在后续请求中决定（例如 `.agents/skills` 指向 `../skills`）。

## 八、范围边界

只做上述目录重组、生成器语义调整、数据路径更新、元数据重生成、文档与缓存输入同步。

不做：不改任何 skill 的正文内容；不改站点页面 / 组件 / 路由 / 样式 / 交互；不新增技能；不改分类体系（沿用 `_data/config.yaml` 的 6 个分类）；不修改 `PRD.md`；不重构 `packages/content` 的其它逻辑。
