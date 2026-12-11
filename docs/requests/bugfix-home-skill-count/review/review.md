# Review：首页已发布技能数量

## 1. 独立复核

| 复核项 | 方式 | 结论 |
|--------|------|------|
| 是否真的修在数据源而不是展示兜底 | 直读 `HomeView.vue` | 数量由 `publishedSkills.length` 派生，模板只做插值；无 `??` / 三元兜底 |
| 是否只改必要处 | `git status` | 2 个文件、共 3 处编辑 + 1 处函数删除 |
| 「最新技能」是否被改变 | 产物断言 | 卡片链接 4 个，与修复前一致 |
| 死代码是否清理 | 全仓搜索 | `getLatestSkills` 0 引用，函数已删除 |
| 单次加载 | 直读 | 只调用一次 `loadPublishedSkills()`，总数与切片共用同一数组 |
| 类型与构建 | 实跑 | typecheck 2/2、build 9 页、test 27 用例全绿 |

## 2. Verdict 登记

| Verdict | 结果 | 依据 |
|---------|------|------|
| requirement consistency | **pass** | 用户要求「处理这个bug」；数量文案与实际一致，其它展示不变 |
| source grounding | **pass** | 仅数字变化，措辞逐字未动；无未授权文案改动 |
| business logic correctness | **pass** | 根因（用切片长度当总数）在数据派生层修复，非展示层兜底 |
| syntax / type correctness | **pass** | typecheck 通过 |
| runtime safety | **pass** | SSG 产物实测 7；无运行时分支新增 |
| code organization | **pass** | 总数与预览切片成为两个语义清晰的变量 |
| maintainability | **pass** | 删除了诱导误用的 `getLatestSkills` |
| technical debt control | **pass** | 无残留引用、无新抽象 |
| pattern fit | **pass** | Level 0 direct code |
| destructive operation safety | **pass** | 仅删除一个无调用方的函数，typecheck 兜底 |
| evidence coverage | **pass** | 产物正则提取 + 链接计数 + 等价性论证 |
| doc-implementation parity | **pass** | 无文档需同步 |
| human review readiness | **pass** | 2 文件、diff 可逐行审阅 |
| functional programming | **pass** | 派生值为纯计算，无副作用 |
| self-healing loop assessment | **pass** | 1 次迭代，0 未闭环 blocker |

`api contract` / `styling` / `page-design`：**n/a**。

## 3. Blocking issues

无。

## 4. Non-blocking issues

| ID | 问题 | 建议 |
|----|------|------|
| N-1 | view 级测试缺失，模板绑定类缺陷无自动化守卫 | 见 F-1 |
| N-2 | 文案「示例技能」措辞与实际（真实技能）略有出入 | 既有文案，未在本次范围 |

## 5. Accepted risks

| ID | 风险 | 理由 |
|----|------|------|
| R-1 | 无自动化守卫，未来可能再次绑错变量 | 结构上已拆分总数/切片两个变量；补 view 用例需引入首个挂载测试，超出本次范围 |
| R-2 | 删除 `getLatestSkills` 属 API 面收缩 | 全仓 0 引用，typecheck 与测试兜底 |

## 6. Follow-up items

| ID | 事项 |
|----|------|
| F-1 | 为 `HomeView` 补首个 `@vue/test-utils` 用例（断言数量文案 = 已发布总数、卡片 = 4），同时建立 view 级测试基础设施 |
| F-2 | 顺带评估文案「示例技能」是否应改为「技能」 |

## 7. 结论

**Review 通过，无 blocking issue。** 数量文案改为已发布技能真实总数（当前 7），「最新技能」仍为 4 条，根因在数据派生层修复并清理了诱导误用的函数。

进入 complete。
