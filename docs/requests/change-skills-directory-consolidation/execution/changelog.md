# Execution Changelog：暴露技能统一到根 `skills/`

- 请求：`change-skills-directory-consolidation`
- 上游：`spec/spec.md`（approved）、`design/architecture-design.md`、`plan/plan.md`（approved）

---

## 1. 任务结果

| 任务 | 状态 | 结果 |
|------|------|------|
| T1 目录重组 | done | 7 个技能 + `config.yaml` 迁入 `skills/`；`_data/`、`.agents/skills/` 删除 |
| T2 重写生成器 | done | 原地写入 + 孤儿清理 + 单张映射表 + 未知目录回退 |
| T3 内容包路径 | done | 2 处数据路径 + 3 处测试断言 + 1 处夹具文案 |
| T4 缓存输入 | done | 3 处 `inputs` 由 `_data/**` 改为 `skills/**` |
| T5 重生成 + diff | done | 生成 7 条；既有 4 条逐字段一致（仅路径行变化）；幂等 |
| T6 README | done | 目录表 + 内容维护节改写 |
| T7 全量验证 | done | 见 `verification/verification.md` |

## 2. 目录迁移明细

| 原路径 | 新路径 | 方式 |
|--------|--------|------|
| `_data/config.yaml` | `skills/config.yaml` | `git mv` |
| `.agents/skills/backend-agent-framework` | `skills/backend-agent-framework` | `git mv` |
| `.agents/skills/frontend-agent-framework` | `skills/frontend-agent-framework` | `git mv` |
| `.agents/skills/novel-agent-framework` | `skills/novel-agent-framework` | `git mv` |
| `.agents/skills/skill-generator` | `skills/skill-generator` | `git mv` |
| `.agents/skills/ai-image-prompt-framework` | `skills/ai-image-prompt-framework` | `Move-Item`（迁移前为未跟踪文件） |
| `.agents/skills/ai-microdrama-prompt-studio` | `skills/ai-microdrama-prompt-studio` | `Move-Item`（同上） |
| `.agents/skills/ai-music-video-prompt-studio` | `skills/ai-music-video-prompt-studio` | `Move-Item`（同上） |
| `_data/real-skills/*/SKILL.yaml`（5 条） | 删除，由生成器在 `skills/*/SKILL.yaml` 重生成 | 生成物 |

技能正文（`SKILL.md`、`subskills/`、`references/`、`agents/`）内容零改动。

## 3. 修改文件

| 文件 | 改动 | 对应 spec |
|------|------|----------|
| `scripts/generate-real-skill-data.mjs` | 重写：读写根改为 `skills/`；原地写 `SKILL.yaml`；孤儿清理；映射表收敛；移除整目录重建 | IN-4、IN-5、第 4/5 节 |
| `packages/content/src/config/site-config.ts` | `?raw` 路径 → `skills/config.yaml` | IN-6 |
| `packages/content/src/skills/load-skill-records.ts` | glob → `skills/*/SKILL.yaml`（单层） | IN-6 |
| `packages/content/src/skills/load-skill-records.test.ts` | glob / key 断言 / 条数 5→7 / id 集合 / installCommand | IN-8 |
| `packages/content/src/adapters/skill-adapter.test.ts` | 夹具 installCommand 文案 | IN-8 |
| `turbo.json` | 3 处 `inputs` → `$TURBO_ROOT$/skills/**` | IN-7 |
| `README.md` | 目录表、缓存说明、内容维护节 | IN-9 |

## 4. 生成器关键实现

1. `repoRoot` / `skillsRoot` 由脚本自身位置解析，不依赖 `process.cwd()`。
2. `skillPresentations` 单表承载 7 个技能的展示名 / 简述 / 分类 / 附加标签；未知目录回退为 frontmatter `name` + 通用文案 + `devtools` + `工作流`。
3. 只遍历 `skills/` 直接子目录、只认 `SKILL.md`、只写同级 `SKILL.yaml`。
4. 孤儿清理仅删除「有 `SKILL.yaml` 无 `SKILL.md`」的文件；不触碰 `config.yaml` 与技能内容。
5. 汇总输出 `Generated <n> skill records in skills`。

## 5. 新增 / 删除产物

- 新增：`skills/*/SKILL.yaml` × 7（生成）。
- 删除：`_data/`（含 5 条旧记录）、`.agents/skills/`（空目录）。

## 6. 执行期注记（非仓库缺陷）

| ID | 现象 | 处置 |
|----|------|------|
| N-1 | 首次备份旧记录用 `Copy-Item */SKILL.yaml` 到同一目录，同名文件互相覆盖，仅剩 1 份 | 改为每技能一个子目录重新备份后才删除 `_data`；备份位于临时目录，diff 通过 |
| N-2 | PowerShell `String.Split('...')` 把字符串当 `char[]`，导致计数为 215 | 改用 `[regex]::Matches` + `Escape` 计数 |
| N-3 | 用中文串做 `Select-String -SimpleMatch` 命中为 0，属命令行编码问题 | 改用 ASCII 片段 + node 读 UTF-8 校验 |

## 7. 未在本请求范围内处理

| 项 | 说明 |
|----|------|
| `skills/skill-generator/SKILL.md` 第 15 / 30 行仍写 `.agents/skills/` | 属该 skill 的正文（对**使用者仓库**的默认建议路径），不是本仓库实现文档；按 spec「不改技能正文」保留 |
| `PRD.md` 仍写 `_data/config.yaml`、`_data/skills/` | 冻结需求快照，既有偏差另行处理（Q9） |
| `.agents/skills` 作为 agent 技能发现目录已消失 | 用户明确要求；兼容方案见 clarifications Q6 |

## 8. 回滚

`git reset --hard <pre-change-sha>`；技能内容全程移动而非删除，无数据损失。
