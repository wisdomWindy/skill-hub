# Review：Node 版本统一为 26

## 1. 独立复核

| 复核项 | 方式 | 结论 |
|--------|------|------|
| 全部版本来源 | 读文件 + 程序化比对 | 6 处声明（dotfiles ×2、`engines`、CI、`@types/node` 声明与实际解析）全部指向 26 |
| 是否留有第二套来源 | 定向搜索 11 个配置/文档文件 | `none` |
| CI 其余条款 | YAML 解析 + 既有断言 | `pnpm test` 步骤、`pnpm install --frozen-lockfile`、`BASE_PATH`、`path: ./apps/web/dist`、权限与 job 结构均未变 |
| 契约断言是否有效 | 负向对照（改回 24） | 精确报 `to contain 'node-version: 26'` 并 exit 1；按字节还原 |
| `@types/node` 升级风险 | `pnpm typecheck` | 两包通过，无新增类型错误，无需回退 |
| 行为回归 | test / build | 27 用例全绿、构建 9 页，与升级前一致 |
| lockfile 可用性 | `pnpm install --frozen-lockfile` | exit 0（CI 走这条路径） |
| 反向来源审计 | 从 diff 反推 | 全部为工程配置，无产品可见变更 |

## 2. Verdict 登记

| Verdict | 结果 | 依据 |
|---------|------|------|
| requirement consistency | **pass** | 「统一为26」在 6 个版本来源上全部落地，并由契约测试锁定 CI 侧 |
| source grounding | **pass** | 产品可见 delta：none |
| business logic correctness | **pass** | 未改动任何源码逻辑；27 用例与 9 页产物不变 |
| syntax / type correctness | **pass** | `pnpm typecheck` 2/2（含 `@types/node` 26） |
| runtime safety | **pass** | 本地 Node 26 下 install / test / build 全通过；`engines=26.x` 与本机 `v26.13.1` 匹配 |
| code organization | **pass** | 版本声明仍集中在 `.nvmrc` / `.node-version` / `engines` / CI，未新增来源 |
| maintainability | **pass** | CI Node 版本由契约测试锁定，与 pnpm 版本同等待遇 |
| technical debt control | **pass** | 收回此前的 `>=24.0.0` 放宽，避免「声明支持 24 但无人验证」的假承诺 |
| pattern fit | **pass** | Level 0 direct code（版本 pin 直改） |
| destructive operation safety | **pass** | 负向对照改动按字节备份还原（`byte-identical: True`） |
| evidence coverage | **pass** | 一致性矩阵 + 行为回归 + 负向对照 + frozen lockfile 四组证据 |
| doc-implementation parity | **pass** | README 与 `engines` / dotfiles / CI 一致 |
| human review readiness | **pass** | 7 文件、逐行为字面量替换，可逐行审阅 |
| functional programming | **n/a** | 无逻辑变更 |
| self-healing loop assessment | **pass** | 1 次迭代，0 未闭环 blocker |

`api contract` / `styling` / `page-design`：**n/a**。

## 3. Blocking issues

无。

## 4. Non-blocking issues

| ID | 问题 | 建议 |
|----|------|------|
| N-1 | `docs/requests/**` 历史工件仍写 Node 24 | 属历史记录，不追改；对外文档以 README 为准 |
| N-2 | `pnpm install` 带来 `+10 −9` 包变动 | 均为 `@types/node` 依赖树（`undici-types` 等），无运行时影响；类型检查通过可佐证 |
| N-3 | `engines` 收严为 `26.x` 后，Node 27 会出现 engine 警告 | 有意为之；未来升级按本请求同样流程走一遍 |

## 5. Accepted risks

| ID | 风险 | 理由 | 触发条件 |
|----|------|------|---------|
| R-1 | Node 24 不再受支持 | 用户明确要求统一为 26；此前 `>=24` 只是为避免本机告警而放宽，并非真实支持承诺 | 若需兼容 24，应恢复 `>=24` 并加 CI 矩阵 |
| R-2 | CI 首次在 Node 26 运行可能有环境差异 | 本地即 Node 26，同一 `pnpm install` 路径已验证；测试内 Web Storage 规避按能力检测 | 首次 `main` 推送后观察流水线 |
| R-3 | `@types/node` 26 的补丁更新可能带入类型变化 | 锁定 major（`^26.6.12`），补丁级更新风险低 | CI 的 `pnpm test` 与本地 typecheck 会拦住 |

## 6. Follow-up items

| ID | 事项 |
|----|------|
| F-1 | 首次推送后确认 CI 在 Node 26 上跑通（install → test → build → deploy） |
| F-2 | 若将来要支持多版本，再评估新增 CI 版本矩阵（本次刻意不做） |

## 7. 结论

**Review 通过，无 blocking issue。** Node 版本在本地版本文件、`engines`、CI、类型包与文档五处统一为 26，CI 侧由契约测试锁定；行为零回归（27 用例、9 页产物、typecheck 全通过），并顺带收回了此前为避免告警而放宽的 `>=24.0.0`。

进入 complete。
