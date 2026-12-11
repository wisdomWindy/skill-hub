# 请求：生成器别名 + 契约测试门禁

## 一、请求来源

| 项目 | 内容 |
|------|------|
| 请求类型 | direct-change（用户要求执行上一请求遗留的建议项） |
| 用户原话 | 「执行你的建议」 |
| 被执行的建议 | F-1：根 `package.json` 增加 `generate:skills` 别名，README 改用该命令；F-4：为生成器补契约测试（幂等 + 7 条记录 id 集合 + 文案来源），把人工 diff 变成自动门禁 |
| 创建日期 | 2026-12-11 |
| speed_profile | S2 scoped |

## 二、目标（goal contract）

1. 从仓库根 `pnpm generate:skills` 即可重新生成技能元数据（不再要求手敲 `node scripts/...`）。
2. 生成器具备自动化契约测试，覆盖：既有文案来源、记录 id 集合、安装路径、分类合法性、幂等、孤儿清理边界。
3. `pnpm test` 自动执行该测试；记录与技能正文漂移时测试失败。

## 三、done signal

| # | 完成信号 | 观察方式 |
|---|---------|---------|
| D1 | 根 `pnpm generate:skills` 成功且幂等 | 命令退出码 + 产物哈希不变 |
| D2 | 新增契约测试文件，`pnpm test` 全绿 | turbo test 输出 |
| D3 | 故意篡改一条 `SKILL.yaml` 后测试失败（负向对照） | 实跑 + 恢复 |
| D4 | 测试不修改仓库文件（漂移检查只读） | 测试运行前后 `skills/` 哈希对比 |
| D5 | `pnpm typecheck` / `pnpm build`（9 页）不受影响 | 命令退出码 + 页数 |
| D6 | README 使用 `pnpm generate:skills`，目录说明与新位置一致 | 文本检查 |

## 四、最小上下文

`scripts/generate-real-skill-data.mjs`（现生成器）、`packages/content/package.json` + `vitest.config.ts`、`skills/*`（数据）、`README.md`、根 `package.json`、`packages/content/src/skills/load-skill-records.test.ts`（既有断言风格参照）。

## 五、人工交接点

无待确认项：两项建议由用户在上一请求的 review 中提出并由本次指令确认执行。生成器迁移位置（移入 `packages/content/scripts/`）为实现手段，记录于 `design/architecture-design.md`。

## 六、范围边界

只做别名、生成器可测化（纯逻辑模块 + 入口分离）、契约测试、README 与脚本路径更新。

不做：不改记录内容与技能正文；不改站点代码；不改分类体系；不加 symlink 兼容层；不处理 `PRD.md` 同步；不重构生成器的输出格式。
