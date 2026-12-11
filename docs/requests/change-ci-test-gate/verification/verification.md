# Verification：CI 增加 `pnpm test` 门禁

- 验证对象：`spec/spec.md` AC-1..AC-6
- 环境：Windows / Node v26.13.1 / pnpm 11.28.5 / turbo 2.11.14

## 1. 验收标准

| AC | 标准 | 验证方式 | 结果 | 证据 |
|----|------|---------|------|------|
| AC-1 | `deploy.yml` 含 `Run tests` 且 `run: pnpm test`，位于 `run: pnpm build` 之前 | YAML 解析 + 步骤枚举 | **pass** | 步骤顺序：1 Checkout、2 Setup pnpm、3 Setup Node、4 Install dependencies、**5 Run tests**、6 Build static site、7 Upload Pages artifact；`test index=4 build index=5 orderOK=true` |
| AC-2 | `pnpm test` 通过（含新断言） | 实跑 | **pass** | content 4 文件 / 15 用例、web 4 文件 / 12 用例，合计 **27 用例全绿**，`Tasks: 2 successful` |
| AC-3 | `deploy.yml` 合法 YAML，job / 权限 / 其余步骤未变 | `yaml.parse` + 结构比对 | **pass** | `job keys=build,deploy`、`permissions=contents,pages,id-token`、上传路径 `./apps/web/dist`、`BASE_PATH` 仍在构建步骤；其余 6 个步骤名称与顺序不变 |
| AC-4 | 本地按 CI 顺序实跑全通过，产物 9 页 | 实跑 | **pass** | `pnpm install --frozen-lockfile` exit 0 → `pnpm test` exit 0 → `BASE_PATH=/skill-hub/ pnpm build` exit 0、`Rendering Pages... (9)`、详情页 7 个 |
| AC-5 | `pnpm typecheck` 仍通过 | 实跑 | **pass** | `Tasks: 2 successful, 2 total` |
| AC-6 | README 部署章节提到 CI 先跑测试 | 文本检查 | **pass** | 新增段落：构建前执行 `pnpm test`，漂移的记录会让流水线失败而不是被发布 |

## 2. 负向对照

| 操作 | 期望 | 实测 |
|------|------|------|
| 临时删除 `Run tests` 步骤后跑 web 测试 | 契约测试失败 | `AssertionError: expected ... to contain 'run: pnpm test'`；`Tests 1 failed / 11 passed`；`exit=1` |
| 从字节备份恢复 | 内容完全还原 | `restored byte-identical: True` |

说明新断言不是「永远通过」的装饰：删掉 CI 步骤会立即被测试拦住。

## 3. 反向 source-grounding 审计

| 变更 | 产品可见 | 授权 |
|------|---------|------|
| CI 增加测试步骤 | 否 | SRC-1、SRC-2、SRC-3 |
| 契约断言 | 否 | SD-1 |
| README 一句 | 否（实现文档） | SD-2 |

结论：`product-content delta: none`。

## 4. 已知限制

| 项 | 说明 |
|----|------|
| 未在真实 GitHub Actions 上执行 | 本地无法运行 Actions 运行时；以「同一条命令序列 + 同版本工具」模拟 |
| CI 使用 Node 24，本地 Node 26 | 测试内的 Web Storage 规避按运行时能力检测，Node 24 下不传该参数；若首次 CI 失败，回滚该步骤即可 |
| 未加 `pnpm typecheck` 步骤 | 超出本次指令范围，记为后续可选项 |

## 5. self-healing 评估

| 项 | 结果 |
|----|------|
| 迭代次数 | 1（无跨阶段回流） |
| 未闭环 blocker | 0 |
| self-healing loop compliance | **pass** |

## 6. 结论

**AC-1..AC-6 全部 pass。** 可进入 review。
