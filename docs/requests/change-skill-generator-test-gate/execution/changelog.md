# Execution Changelog：生成器别名 + 契约测试门禁

- 请求：`change-skill-generator-test-gate`
- 上游：`spec/spec.md`（approved）、`design/architecture-design.md`、`plan/plan.md`（approved）

---

## 1. 任务结果

| 任务 | 状态 | 结果 |
|------|------|------|
| T1 拆分并迁移生成器 | done | 纯逻辑 `skill-records.mjs` + CLI `generate-skill-records.mjs`；根 `scripts/` 删除 |
| T2 `generate:skills` 别名 | done | content 包定义命令，根 `pnpm --filter` 委托 |
| T3 契约测试 | done | `skill-records.test.mjs` 8 个用例；vitest include 扩展 |
| T4 README | done | 命令改 `pnpm generate:skills`；目录表去根 `scripts` 行 |
| T5 全量验证 | done | 见 `verification/verification.md` |

## 2. 新增文件

| 文件 | 说明 |
|------|------|
| `packages/content/scripts/skill-records.mjs` | 纯逻辑：映射表、`renderSkillRecord`、`listSkillNames`、`removeOrphanRecords`、`generateSkillRecords` |
| `packages/content/scripts/generate-skill-records.mjs` | CLI 入口：解析 `packageRoot → repoRoot → skillsRoot`，打印汇总 |
| `packages/content/scripts/skill-records.test.mjs` | 8 个契约用例（T-1..T-8） |

## 3. 修改文件

| 文件 | 改动 |
|------|------|
| `packages/content/package.json` | +`generate:skills` |
| `packages/content/vitest.config.ts` | include 增加 `scripts/**/*.test.mjs` |
| `package.json`（根） | +`generate:skills`（`pnpm --filter` 委托） |
| `README.md` | 目录表删除根 `scripts` 行；生成命令改为 `pnpm generate:skills`；补充测试对生成器的守护说明 |

## 4. 删除

| 路径 | 原因 |
|------|------|
| `scripts/generate-real-skill-data.mjs` | 拆分迁入 `packages/content/scripts/` |
| `scripts/`（空目录） | 迁移后无内容 |

## 5. 行为等价证据

| 项 | 结果 |
|----|------|
| 迁移前后 7 份 `SKILL.yaml` | SHA256 全部一致（0 漂移） |
| CLI 输出 | 仍为 `Generated 7 skill records in skills` |
| 生成器写入边界 | 仍只写 `skills/*/SKILL.yaml`；孤儿清理行为不变 |
| 站点 | 构建仍 9 页，7 个详情页 |

## 6. 执行期注记

| ID | 现象 | 处置 |
|----|------|------|
| N-1 | `git rm` 报「local modifications」失败，随后 `Remove-Item` 已删除文件 | 文件已从工作区移除，git 显示 ` D`；无需额外动作 |
| N-2 | 本机为 PowerShell 5.1，`Set-Content -Encoding utf8NoBOM` 不支持，两次 JSON 重写失败 | 改为定向文本编辑，避免整文件重排 |
| N-3 | `$ErrorActionPreference='Stop'` 下 pnpm 向 stderr 打印脚本回显会被当作终止错误 | 验证脚本去掉 `Stop`，改为显式检查 `$LASTEXITCODE` |
| N-4 | 首版孤儿清理用例失败（`generated:2, removed:[]`） | 测试夹具 `writeTempSkill` 总会写 `SKILL.md`，"孤儿"实际不是孤儿；新增 `includeSkillMd` 选项后通过 |

N-4 属测试夹具缺陷，属 execute 阶段内部修正，未构成仓库逻辑缺陷。

## 7. 未处理

| 项 | 说明 |
|----|------|
| F-2 `.agents/skills` 目录链接 | 与用户先前指令相悖，本次不做 |
| F-3 `PRD.md` 对齐 | 需单独需求 |
| `packages/content/scripts/*.mjs` 无类型检查 | 有意为之（见 clarifications Q6），行为由 8 个用例锁定 |

## 8. 回滚

把三个 `.mjs` 合回单个根脚本、删除测试、回退 4 个配置文件即可；无数据变更。
