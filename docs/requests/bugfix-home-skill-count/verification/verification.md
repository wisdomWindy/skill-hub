# Verification：首页已发布技能数量

- 环境：Node v26.13.1 / pnpm 11.28.5 / turbo 2.11.14

## 1. 验收标准

| AC | 标准 | 验证方式 | 结果 | 证据 |
|----|------|---------|------|------|
| AC-1 | 构建产物首页包含「7 个已发布的示例技能」 | 产物正则提取 | **pass** | `apps/web/dist/index.html` 提取到 `7 个已发布的示例技能` |
| AC-2 | 最新技能卡片数仍为 4 | 产物链接计数 | **pass** | 首页 `/skills/agent-*` 链接数 = 4 |
| AC-3 | 数字由已发布总数派生，不再用切片长度计数 | 源码审阅 | **pass** | `HomeView.vue` 模板改为 `{{ publishedSkillCount }}`；`publishedSkillCount = publishedSkills.length`；模板中已无 `latestSkills.length` |
| AC-4 | `getLatestSkills` 已删除且全仓无引用 | 搜索 + typecheck | **pass** | `apps/web/src` 内 `getLatestSkills` 命中 `none`；`pnpm typecheck` 未报未定义 |
| AC-5 | test / typecheck / build 通过 | 实跑 | **pass** | test 8 文件 / 27 用例全绿；typecheck `Tasks: 2 successful`；build `Rendering Pages... (9)`，产物 12 文件 |
| AC-6 | 其它页面文案与行为不变 | diff 范围 | **pass** | 仅 `HomeView.vue` 与 `skill-queries.ts` 两个文件变更 |

## 2. 缺陷修复前后对比

| 项 | 修复前 | 修复后 |
|----|--------|--------|
| 首页数量文案 | 「4 个已发布的示例技能」 | 「7 个已发布的示例技能」 |
| 数字语义 | 预览切片长度（恒 4） | 已发布总数（随数据变化） |
| 首页最新卡片 | 4 张 | 4 张（不变） |
| 数据加载次数 | 1 次（仅切片） | 1 次（总数与切片共用） |

## 3. 等价性论证

`loadPublishedSkills()` 未指定 `sort` 时，`filterSkillSummaries` 调用 `sortSkillSummaries(filtered, undefined)`，走 `createdAtTimestamp` 降序分支，与旧 `getLatestSkills(4)` 内部 `loadPublishedSkills({ sort: 'latest' })` 同序；因此 `slice(0, 4)` 与旧实现输出一致。

## 4. 测试缺口（明确记录）

该缺陷属模板绑定类，仓库当前没有任何 view 级挂载测试，故无自动化守卫。本次验证依赖构建产物断言（SSG 产物即最终渲染结果）。
结构上已把「总数」与「预览切片」拆为两个变量，显著降低同类误用复发概率；建议后续补 `HomeView` 的 `@vue/test-utils` 用例（见 review follow-up）。

## 5. self-healing 评估

| 项 | 结果 |
|----|------|
| 迭代次数 | 1（一次修复即通过） |
| 未闭环 blocker | 0 |
| self-healing loop compliance | **pass** |

## 6. 结论

**AC-1..AC-6 全部 pass。**
