# Spec：首页「已发布技能数量」显示错误（S1 compact）

## 1. Source grounding

| 项 | 标签 | 引用 |
|----|------|------|
| 缺陷现象与位置 | code-fact | `HomeView.vue:14`、`HomeView.vue:103`、线上首页实测 |
| 期望行为（显示总数、卡片仍 4 条） | 用户确认 | 「处理这个bug」+ 缺陷事实 |
| 文案措辞保持不变 | 代码事实 | 既有文案，用户未要求改文案 |

产品可见 delta：**有，且仅限数字**——文案从错误的 `4` 变回真实总数（当前 7）。措辞不变。

## 2. 缺陷机制与修复合同

| 现状 | 修复后 |
|------|--------|
| `latestSkills = getLatestSkills(4)`；模板用 `latestSkills.length` | `publishedSkills = loadPublishedSkills()`；`latestSkills = publishedSkills.slice(0, 4)`；`publishedSkillCount = publishedSkills.length` |
| 数量语义 = 预览切片长度 | 数量语义 = 已发布总数 |

约束：

1. `loadPublishedSkills()` 默认按 `latest` 排序（`filterSkillSummaries` 在 `sort` 未指定时按 `createdAtTimestamp` 降序），因此 `slice(0, 4)` 与 `getLatestSkills(4)` **结果完全等价**，「最新技能」区行为不变。
2. 只调用一次数据加载，不重复解析 YAML。
3. 模板数字绑定到 `publishedSkillCount`，不再引用任何切片长度。
4. 文案文字（「目录中已经接入 … 个已发布的示例技能。」）逐字不变。
5. `getLatestSkills` 在修复后无任何生产调用方，按「移除行为后清理独占依赖」原则删除；其语义正是导致本缺陷的「截断后再数长度」误用源。

## 3. 验收标准

| AC | 标准 |
|----|------|
| AC-1 | 构建产物首页包含「7 个已发布的示例技能」 |
| AC-2 | 首页最新技能卡片数为 4（与修复前一致） |
| AC-3 | 数字由已发布总数派生：`HomeView.vue` 中不再出现 `latestSkills.length` 用于计数 |
| AC-4 | `getLatestSkills` 已从 `skill-queries.ts` 删除，且全仓无引用 |
| AC-5 | `pnpm test`（27 用例）/ `pnpm typecheck` / `pnpm build`（9 页）全通过 |
| AC-6 | 其它页面文案与行为不变（仅 `HomeView.vue` 与 `skill-queries.ts` 变更） |

## 4. 质量约束

- 不引入新的 helper / 常量 / 查询函数；直接用既有 `loadPublishedSkills()`。
- 不改 `sortSkillSummaries` / `filterSkillSummaries` 语义。
- 不做无关格式化，diff 仅限两处。
- TypeScript：`publishedSkills` 类型为 `SkillSummary[]`，无需新类型。

## 5. 测试缺口（记录）

本仓库没有任何 view 级测试（无 `@vue/test-utils` 挂载用例），因此该模板绑定类缺陷暂无自动化守卫。
本次以「构建产物断言」作为验证证据，并记录后续项：为 `HomeView` 补首个 view 用例。结构上本次修复把「总数」与「预览切片」拆成两个变量，可降低同类误用复发概率。

## 6. Risks

| 风险 | 缓解 |
|------|------|
| 顺手改动影响「最新技能」排序 | 显式断言 `slice(0,4)` 与旧 `getLatestSkills(4)` 等价（同为 latest 排序后取前 4） |
| 删除 `getLatestSkills` 影响隐藏调用方 | 全仓搜索确认仅 HomeView 使用；删除后 `pnpm typecheck` 兜底 |
