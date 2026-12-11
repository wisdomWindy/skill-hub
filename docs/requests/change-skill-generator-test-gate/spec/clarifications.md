# Clarifications：生成器别名 + 契约测试门禁

| ID | 问题 | 决策 | 依据 |
|----|------|------|------|
| Q1 | 生成器是否移入 `packages/content/` | 是，迁入 `packages/content/scripts/` | 脚本单文件 + 顶层副作用无法被 import 测试；content 包已具备 node 环境 vitest，且内容记录本就属于内容域 |
| Q2 | 测试文件扩展名 | `.mjs` | 被测模块是纯 ESM JS；用 `.ts` 需补 `.d.mts` 或放宽 `allowJs`，收益不抵成本 |
| Q3 | 漂移检查方式 | `renderSkillRecord(...)` 与已提交文件逐字节比较 | 只读，避免测试改仓库；比「跑 CLI 再 diff」更窄、更快 |
| Q4 | 是否保留根 `scripts/` 目录 | 删除（空目录） | 仅有一个生成器，迁走后无内容 |
| Q5 | 根脚本如何委托 | `pnpm --filter @skill-hub/content generate:skills` | 与现有 `test:watch` 的委托方式一致，不重复实现路径逻辑 |
| Q6 | 是否把 `.mjs` 纳入 `tsc` | 不纳入 | `tsconfig.include` 保持 `src/**/*.ts`；模块契约由测试锁定 |
| Q7 | 是否顺带补 F-2（`.agents/skills` 链接）或 F-3（PRD 对齐） | 不做 | 用户仅要求执行建议中的 F-1 与 F-4；F-2 与用户先前指令相悖，F-3 需单独需求 |

## 开放问题

无。
