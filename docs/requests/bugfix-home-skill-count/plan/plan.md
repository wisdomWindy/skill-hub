# Plan：首页「已发布技能数量」显示错误

| ID | 任务 | 验收 |
|----|------|------|
| T1 | `HomeView.vue` 改为单次加载并区分总数与预览切片 | AC-1、AC-2、AC-3 |
| T2 | 删除失去调用方的 `getLatestSkills` | AC-4 |
| T3 | 验证：构建产物断言 + 全量测试 + typecheck + 页数 | AC-1..AC-6 |

## T1 数据派生与模板绑定

```ts
// before
const latestSkills = getLatestSkills(4)
// 模板：{{ latestSkills.length }}

// after
const publishedSkills = loadPublishedSkills()
const latestSkills = publishedSkills.slice(0, 4)
const publishedSkillCount = publishedSkills.length
// 模板：{{ publishedSkillCount }}
```

```mermaid
flowchart TD
  A[开始] --> B[换 import 为 loadPublishedSkills]
  B --> C[一次加载 publishedSkills]
  C --> D[latestSkills = slice 0,4]
  D --> E[publishedSkillCount = length]
  E --> F[模板绑定 publishedSkillCount]
  F --> G{文案文字未变且引用正确?}
  G -->|否| F
  G -->|是| H[成功出口]
```

## T2 清理 `getLatestSkills`

删除函数定义；`pnpm typecheck` 若报未使用或缺失引用则回查调用方。

```mermaid
flowchart LR
  A[开始] --> B[删除函数]
  B --> C{全仓仍引用?}
  C -->|是| D[修正调用方] --> C
  C -->|否| E[typecheck 通过]
  E --> F[成功出口]
```

## T3 验证

顺序：`pnpm build` → 断言 `dist/index.html` 含「7 个已发布的示例技能」且首页卡片 4 张 → `pnpm test` → `pnpm typecheck` → 页数 9。

```mermaid
flowchart LR
  A[开始] --> B[build]
  B --> C{产物含 7 个 + 4 卡片?}
  C -->|否| D[回 T1]
  D --> B
  C -->|是| E[test + typecheck]
  E --> F{全绿?}
  F -->|否| G[按类回流 T1/T2]
  G --> B
  F -->|是| H[写 verification / review]
```
