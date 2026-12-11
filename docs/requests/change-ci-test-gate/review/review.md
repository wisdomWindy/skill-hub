# Review：CI 增加 `pnpm test` 门禁

## 1. 独立复核

| 复核项 | 方式 | 结论 |
|--------|------|------|
| `deploy.yml` 改动范围 | 直读全文 | 只多一个 `Run tests` 步骤；其余步骤、`permissions`、`concurrency`、`env`、`with` 逐字未变 |
| 步骤顺序 | YAML 解析 | 1 Checkout → 2 Setup pnpm → 3 Setup Node → 4 Install → **5 Run tests** → 6 Build → 7 Upload |
| 失败语义 | 逻辑推演 | 测试步骤位于上传 artifact 之前，非 0 退出会终止 job，不产生 Pages artifact，`deploy` job 因 `needs: build` 不执行 |
| 测试可靠性 | turbo 语义 | `test.dependsOn: ["^build"]`；content 无 build 任务，故测试步骤不会触发构建，与「先测后建」无冲突 |
| 契约断言是否可被绕过 | 负向对照 | 删除步骤后断言精确失败；顺序断言用 `run:` 命令行比对，不依赖步骤名 |
| README | 直读 | 新增段落与 workflow 行为一致 |
| 反向来源审计 | 从 diff 反推 | 无产品可见变更 |

## 2. Verdict 登记

| Verdict | 结果 | 依据 |
|---------|------|------|
| requirement consistency | **pass** | 用户要求「加 pnpm test」，CI 在构建前执行测试并通过契约锁定 |
| source grounding | **pass** | 产品可见 delta：none |
| business logic correctness | **pass** | 不改任何业务代码与测试用例内容 |
| syntax / type correctness | **pass** | YAML 可解析；`pnpm typecheck` 2/2 通过 |
| runtime safety | **pass** | 本地按 CI 顺序实跑通过；失败时早退、不部署 |
| code organization | **pass** | 步骤命名与既有风格一致；断言追加在既有契约测试末尾 |
| maintainability | **pass** | 一行步骤 + 两条断言，无新增抽象 |
| technical debt control | **pass** | 无临时绕过、无 `if:` 条件、无重复缓存配置 |
| pattern fit | **pass** | Level 0 direct code（CI 配置直改） |
| destructive operation safety | **pass** | 负向对照的删除操作按字节备份并还原（`byte-identical: True`） |
| evidence coverage | **pass** | 正向（步骤枚举 + 实跑）+ 负向（删步骤即失败）双向证据 |
| doc-implementation parity | **pass** | README 与 workflow 一致 |
| human review readiness | **pass** | diff 3 文件、可逐行审阅 |
| functional programming | **n/a** | 无业务逻辑变更 |
| self-healing loop assessment | **pass** | 1 次迭代，0 未闭环 blocker |

`api contract` / `styling` / `page-design`：**n/a**。

## 3. Blocking issues

无。

## 4. Non-blocking issues

| ID | 问题 | 建议 |
|----|------|------|
| N-1 | CI 未跑 `pnpm typecheck` | 可作为下一步：与 `pnpm test` 并列成一格 `pnpm test && pnpm typecheck` |
| N-2 | 测试步骤与构建步骤各自独立，重复一次 turbo 启动开销（约 1-2s） | 可忽略；不为省时间合并命令，保持失败原因可读 |

## 5. Accepted risks

| ID | 风险 | 理由 | 触发条件 |
|----|------|------|---------|
| R-1 | CI（Node 24）与本地（Node 26）环境差异 | 测试内的 Web Storage 规避按运行时能力检测，Node 24 下不传该参数 | 首次 push 后若该步骤失败，可先回滚步骤再排查 |
| R-2 | 未在真实 Actions 上验证 | 本地无法运行 Actions 运行时 | 首次 `main` 推送时观察一次完整流水线 |
| R-3 | 测试步骤增加了部署前置时间 | 增量数秒，换取「漂移记录不上线」 | — |

## 6. Follow-up items

| ID | 事项 |
|----|------|
| F-1 | 视需要在 CI 补 `pnpm typecheck`（与测试并列） |
| F-2 | 首次推送后确认 Actions 实跑结果与本地一致 |

## 7. 结论

**Review 通过，无 blocking issue。** CI 现在在构建前执行 `pnpm test`：技能记录一旦与生成器漂移，流水线直接失败且不会产生 Pages 产物；该步骤由契约测试锁定（删除即失败），与 README 描述一致。

进入 complete。
