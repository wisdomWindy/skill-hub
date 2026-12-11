# Source Snapshot：生成器别名 + 契约测试门禁

direct-change，无 PRD。

## 一、Verbatim Source Evidence Index

| ID | 来源 | 原文 |
|----|------|------|
| SRC-1 | 用户指令 | 「执行你的建议」 |
| SRC-2 | 上一请求 `review.md` F-1 | 「根 `package.json` 增加 `"generate:skills": "node scripts/generate-real-skill-data.mjs"`，README 改用该命令」 |
| SRC-3 | 上一请求 `review.md` F-4 | 「为生成器补一个契约测试（幂等 + 7 条记录 id 集合 + 文案来源），把人工 diff 变成自动门禁」 |
| SRC-4 | 上一请求交付说明 | 「加 `pnpm generate:skills` 别名…；给生成器补一个契约测试（幂等 + 7 条 id + 文案来源），把这次靠人工 diff 的把关变成自动门禁」 |

## 二、closed-world allowlist

| 变更项 | 授权 |
|--------|------|
| 根与 content 包新增 `generate:skills` 脚本 | SRC-2、SRC-4 |
| README 改用 `pnpm generate:skills` | SRC-2 |
| 新增生成器契约测试（幂等 / id 集合 / 文案来源） | SRC-3、SRC-4 |
| 生成器拆为纯逻辑模块 + 入口，并移入 `packages/content/scripts/` | 实现手段（SRC-3 要求可测；脚本不可 import 则无法测），记录于 architecture-design ADR-1 |

**产品可见内容 delta：none。** 记录内容、站点页面、技能正文均不变。

## 三、已确认事实（code-fact）

| ID | 事实 |
|----|------|
| CF-1 | 生成器当前位于 `scripts/generate-real-skill-data.mjs`，单文件、顶层副作用，函数未导出 → 无法被 import 测试 |
| CF-2 | `packages/content/vitest.config.ts` 的 `include` 为 `src/**/*.test.ts`，环境 `node` |
| CF-3 | `skills/` 有 7 个技能目录 + `config.yaml`；每条 `skills/<name>/SKILL.yaml` 由生成器产出 |
| CF-4 | `skills/config.yaml` 定义 6 个分类 key |
| CF-5 | 根 `package.json` 现有脚本：`dev / build / preview / typecheck / test / test:watch`，均走 turbo |
| CF-6 | 既有测试共 7 文件 / 19 用例，全绿 |
| CF-7 | 生成器已是幂等的（上一请求已验证 7 份哈希不变） |

## 四、source-derived 后果

| ID | 后果 |
|----|------|
| SD-1 | 生成器逻辑需导出为可 import 的模块，入口保持 CLI 行为（同输出文案） |
| SD-2 | 测试需能在 content 包 `test` 任务下运行（cwd = `packages/content`），仓库根与 `skills/` 位置不能依赖 cwd |
| SD-3 | 漂移检查必须只读，不得在测试中重写仓库文件 |
| SD-4 | 根 `scripts/` 变空后删除；README 目录表去掉该行 |

## 五、技术选择

| ID | 选择 | 理由 |
|----|------|------|
| TA-1 | 生成器迁入 `packages/content/scripts/`，纯逻辑 `.mjs` + 入口 `.mjs` | 内容领域层拥有一条完整链路：读取 `skills/` → 生成记录；避免测试跨包 import 仓库根脚本；content 包已具备 node 环境 vitest |
| TA-2 | 测试文件用 `.mjs`（`scripts/**/*.test.mjs`） | 被测模块是纯 ESM JS，避免给 `.mjs` 补 `.d.mts` 声明或放宽 `allowJs` |
| TA-3 | 漂移检查用「render 结果 vs 已提交文件」而非「跑 CLI 再对比」 | 只读，不会在测试中改仓库；测的是生成器与数据的一致性 |
| TA-4 | 孤儿清理与幂等用临时目录测试 | 不触碰真实 `skills/`，可安全构造「有 SKILL.yaml 无 SKILL.md」场景 |

## 六、missing-source

无。

## 七、out of scope

不改记录文案与站点行为；不改分类；不恢复 `.agents/skills`；不同步 `PRD.md`。
