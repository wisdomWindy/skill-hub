# Review：生成器别名 + 契约测试门禁

- 评审对象：`spec/spec.md`、`design/architecture-design.md`、`plan/plan.md`、`verification/verification.md` 与实际 diff
- 方式：先读模块与测试源码，再对照工件；独立复核 verification 的关键结论

---

## 1. 独立复核

| 复核项 | 方式 | 结论 |
|--------|------|------|
| `skill-records.mjs` 导出面 | 直读 + grep `^export` | 与 spec 第 4 节 8 个导出**完全一致**（见第 2 节 R-1） |
| 写副作用边界 | 直读 | 仅 `removeOrphanRecords`（`unlinkSync`）与 `generateSkillRecords`（`writeFileSync`）；其余为纯函数 |
| 路径解析 | 直读 | `repoRoot` 由 `packageRoot` 推导，不读 `process.cwd()`；测试用向上查找 `pnpm-workspace.yaml` |
| 测试是否写仓库 | 直读 + 哈希 | 只有 T-6/T-7 写 `os.tmpdir()`；`afterEach` 清理；AC-5 哈希差异 0 佐证 |
| 漂移用例是否真有效 | 负向对照 | 篡改一条记录 → 精确命中该用例失败；恢复字节一致 |
| `package.json` 两处脚本 | 直读 | content 定义实现，根仅 `pnpm --filter` 委托，无重复路径逻辑 |
| README | 直读 | 命令、生成器位置、测试守护说明与新结构一致 |
| 反向来源审计 | 从 diff 反推 | 产物哈希零漂移，`product-content delta: none` |

### 评审期发现并当轮修正

| ID | 分类 | 现象 | 处置 |
|----|------|------|------|
| R-1 | code-organization | `toPosixPath` 被导出，但它只有 `renderSkillRecord` 一个内部调用方，扩大了模块公开面 | 收回为内部函数；导出面回到 spec 规定的 8 个符号；复跑 test / typecheck / build 全绿 |

## 2. Verdict 登记

| Verdict | 结果 | 依据 |
|---------|------|------|
| requirement consistency | **pass** | AC-1..AC-8 全部有证据；8 个测试用例与 spec 第 5 节一一对应 |
| source grounding | **pass** | 全部变更为工程侧；产物哈希证明 `product-content delta: none` |
| business logic correctness | **pass** | 生成逻辑语义不变；7 份记录重构前后逐字节一致 |
| syntax / type correctness | **pass** | `pnpm typecheck` 两包通过；`.mjs` 有意不纳入 `tsc`（Q6） |
| runtime safety | **pass** | `pnpm generate:skills` 退出 0；构建 9 页 |
| code organization | **pass** | 逻辑/入口/测试三文件同 owner；写副作用集中在两个函数；导出面最小 |
| maintainability | **pass** | 6 个分散 resolve 逻辑仍是单表；测试把人工 diff 变成自动门禁 |
| technical debt control | **pass** | 根 `scripts/` 删除，无旧引用；无重复路径逻辑 |
| pattern fit | **pass** | Level 0 direct code；未引入 runner 抽象或配置外置 |
| destructive operation safety | **pass** | 删除的是单个脚本；测试写操作只在 tmp；负向对照后按字节恢复 |
| evidence coverage | **pass** | 正向（别名/测试/构建）+ 负向（篡改失败）双向证据 |
| doc-implementation parity | **pass** | README 命令与 `package.json` 一致 |
| human review readiness | **pass** | diff 小且可逐项映射；无 debug/临时代码 |
| functional programming | **pass** | 渲染为确定性纯函数；I/O 集中在编排函数 |
| self-healing loop assessment | **pass** | 2 次迭代，0 未闭环 blocker |

`api contract` / `styling` / `page-design`：**n/a**。

## 3. Blocking issues

无。

## 4. Non-blocking issues

| ID | 问题 | 建议 |
|----|------|------|
| N-1 | `packages/content/scripts/*.mjs` 不在 `tsc` 范围 | 有意（Q6）；若将来逻辑变复杂，可加 JSDoc + `checkJs` |
| N-2 | 测试未覆盖 CLI 入口的路径推导（`packageRoot → repoRoot`） | 由 AC-1 实跑覆盖；如需更强，可加一个 `spawn` 冒烟用例 |
| N-3 | CI 只跑 `pnpm build`，**不跑** `pnpm test` | 见 F-1：门禁目前只在本地生效 |

## 5. Accepted risks

| ID | 风险 | 接受理由 | 触发条件 |
|----|------|---------|---------|
| R-1 | 手工编辑 `SKILL.yaml` 会让 `pnpm test` 失败 | 这正是门禁的目的（记录是生成物） | 若需手改，应改映射表后重跑 `pnpm generate:skills` |
| R-2 | 漂移用例读取真实仓库 `skills/` | 保证测试与数据一致；只读，不写 | 仓库结构再次大改时需同步测试定位逻辑 |
| R-3 | 生成器不在任何类型检查下 | `.mjs` 是为 `node` 直接执行；行为由 8 用例锁定 | 逻辑复杂度上升时补 `checkJs` |
| R-4 | 脚手架不替用户跑生成 | 生成会重写文件，不适合隐式执行 | 若希望 CI 校验生成物，见 F-1 |

## 6. Follow-up items

| ID | 事项 | 优先级 |
|----|------|--------|
| F-1 | 在 `.github/workflows/deploy.yml` 增加 `pnpm test` 步骤，让漂移门禁在 CI 生效（当前只在本地） | 高 |
| F-2 | 需要时给生成器加 `spawn` 冒烟用例覆盖 CLI 路径推导 | 低 |
| F-3 | `.agents/skills` 目录链接（若仍需 agent 本地发现） | 低 |
| F-4 | `PRD.md` 与实现对账 | 低 |

## 7. 结论

**Review 通过，无 blocking issue。** 两项建议均已落地：`pnpm generate:skills` 可从仓库根直接调用且幂等；生成器契约测试进入 `pnpm test`，其中漂移用例经负向对照验证会因人工篡改而失败。重构未改变任何生成产物。

进入 complete。
