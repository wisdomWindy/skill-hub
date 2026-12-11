# Clarifications：暴露技能统一到根 `skills/`

## 已定决策（framework 自动批准，非用户审批）

| ID | 问题 | 决策 | 依据 |
|----|------|------|------|
| Q1 | `skills/` 内部如何组织 | 内容与元数据同处 `skills/<name>/` | SRC-2 用户确认 |
| Q2 | 站点记录是否重生成 | 重生成，7 条 | SRC-3 用户确认 |
| Q3 | 3 个新技能的展示名 / 简述 | 补进生成器映射表，文案锚定各自 `description` | 通用文案与真实用途不符，属错误描述 |
| Q4 | 3 个新技能的分类 | `other`（其他） | 与 `novel-agent-framework`（创作类）先例一致；`devtools` 留给工程类 |
| Q5 | 3 个新技能的附加标签 | `创作` | 与既有 `写作` 标签同类手法，不新增分类体系 |
| Q6 | 是否保留 `.agents/skills` 的 symlink 兼容 | 不保留 | 用户明确「不需要放在 `.agents` 目录中」；记为后续可选项 |
| Q7 | `ai-video-production-framework` 记录 | 随生成器清理消失（源目录已删） | SRC-3 |
| Q8 | 元数据日期 / 版本 | 沿用生成器既有常量，保持确定性 | TA-4 |
| Q9 | `PRD.md` 是否同步 | 不同步 | 冻结需求快照，已有既定偏差（F-3） |

## 开放问题

无。新条目文案来源为各 skill 的 `description`；结构与内容变化均已由用户确认。

## 明确记录的后果

`.agents/skills/` 移除后，仓库内 agent 对 `frontend-agent-framework` 等技能的自动发现路径消失（该目录为 agent 技能发现目录）。按用户指令执行，未增加兼容层。若后续需要恢复，可选方案：`.agents/skills` 作为指向 `../skills` 的目录链接（不复制文件）。
