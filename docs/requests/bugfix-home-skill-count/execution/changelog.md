# Execution Changelog：首页已发布技能数量

## 改动（2 个文件）

### `apps/web/src/views/HomeView.vue`

```diff
-import { getLatestSkills } from '@/features/skills/queries/skill-queries'
+import { loadPublishedSkills } from '@/features/skills/queries/skill-queries'

-const latestSkills = getLatestSkills(4)
+const publishedSkills = loadPublishedSkills()
+const latestSkills = publishedSkills.slice(0, 4)
+const publishedSkillCount = publishedSkills.length
```

模板：

```diff
-目录中已经接入 {{ latestSkills.length }} 个已发布的示例技能。
+目录中已经接入 {{ publishedSkillCount }} 个已发布的示例技能。
```

### `apps/web/src/features/skills/queries/skill-queries.ts`

删除失去唯一调用方的 `getLatestSkills`（`loadPublishedSkills({ sort: 'latest' }).slice(0, limit)`）。

## 决策

| 决策 | 理由 |
|------|------|
| 一次 `loadPublishedSkills()` 同时派生总数与预览切片 | 避免重复解析 YAML，并且把「总数」与「预览 4 条」拆成两个变量，结构上防止再次用切片长度当总数 |
| 删除 `getLatestSkills` | 修复后无生产调用方；其「先截断再取长度」的形态正是本缺陷的误用来源 |
| 不新增 helper / 常量 | 直接使用既有查询函数，无新抽象 |
| 文案措辞不变 | 用户只要求修数字；措辞属既有产品文案 |

## 等价性

`loadPublishedSkills()` 默认按 `createdAtTimestamp` 降序（`filterSkillSummaries` 在未指定 `sort` 时走 latest 分支），`slice(0, 4)` 与旧 `getLatestSkills(4)` 结果完全一致 —— 「最新技能」区行为不变。

## 未处理

| 项 | 说明 |
|----|------|
| view 级自动化测试 | 仓库无 `@vue/test-utils` 挂载用例；本次以构建产物断言验证，建议后续补 HomeView 用例 |
| 文案「示例技能」措辞 | 属既有文案，未在本次范围 |
