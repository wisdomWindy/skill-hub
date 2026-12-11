# Verification：Node 版本统一为 26

- 验证对象：`spec/spec.md` AC-1..AC-7
- 环境：Node v26.13.1 / pnpm 11.28.5 / turbo 2.11.14

## 1. 验收标准

| AC | 标准 | 验证方式 | 结果 | 证据 |
|----|------|---------|------|------|
| AC-1 | `.node-version` 与 `.nvmrc` 均为 `26` | 字节 + 内容检查 | **pass** | 两个文件字节均为 `50,54,13,10`（`26\r\n`），内容 `26` |
| AC-2 | 根 `engines.node` 为 `26.x` | 读配置 | **pass** | `engines=26.x` |
| AC-3 | CI `node-version: 26`，其余条款不变 | YAML 解析 + 断言 | **pass** | `node-version: 26`；契约测试既有 18 条断言全保留且通过 |
| AC-4 | `@types/node` 为 `^26.x`，lockfile 更新且 frozen 可用 | 读配置 + 实跑 | **pass** | 声明 `^26.6.12`，实际解析 `26.6.12`；lockfile 中 `@types/node@26.6.12`；`pnpm install --frozen-lockfile` exit 0 |
| AC-5 | `pnpm test` 全绿；改动 CI 版本会失败 | 实跑 + 负向对照 | **pass** | 8 文件 / **27 用例全绿**；把 CI 改回 `24` 后契约测试报 `to contain 'node-version: 26'`、`Tests 1 failed / 11 passed`、exit 1；按字节还原后 `byte-identical: True` |
| AC-6 | `pnpm typecheck` 通过；`pnpm build` 9 页 | 实跑 | **pass** | typecheck `Tasks: 2 successful`（`@types/node` 26 下无新增类型错误）；build `Rendering Pages... (9)` |
| AC-7 | README 说明 Node 26；配置/文档无残留 Node 24 pin | 文本检查 | **pass** | README：`Node 26 is required; \`.nvmrc\` and \`.node-version\` pin 26.`；对 11 个配置/文档文件的定向搜索命中 `none` |

## 2. 版本一致性矩阵

| 位置 | 值 | 一致 |
|------|-----|------|
| `.node-version` | `26` | ✅ |
| `.nvmrc` | `26` | ✅ |
| 根 `engines.node` | `26.x` | ✅ |
| CI `node-version` | `26` | ✅ |
| `@types/node` 声明 / 实际 | `^26.6.12` / `26.6.12` | ✅ |
| 本机 `node -v` | `v26.13.1` | ✅（满足 `26.x`） |
| README | 「Node 26 is required」 | ✅ |

## 3. 行为回归

| 项 | 迁移前 | 迁移后 |
|----|--------|--------|
| 测试文件 / 用例 | 8 / 27 | 8 / 27（全绿） |
| typecheck | 2/2 通过 | 2/2 通过 |
| 构建页数 | 9（7 详情） | 9（7 详情） |
| 依赖解析 | `@types/node@24.x` | `@types/node@26.6.12`（+10 −9 包，均为 types 依赖树） |

## 4. 反向 source-grounding 审计

| 变更 | 产品可见 | 授权 |
|------|---------|------|
| 版本文件 / engines / CI 版本 | 否 | SRC-1 |
| `@types/node` 升级 | 否（仅类型） | SRC-1（source-derived） |
| README 说明 | 否（实现文档） | SD-1 |
| 契约断言 | 否 | SD-2 |

结论：`product-content delta: none`。

## 5. 已知限制

| 项 | 说明 |
|----|------|
| 未在真实 GitHub Actions 执行 | 本地无 Actions 运行时；本地即 Node 26，与 CI 目标一致 |
| Node 24 未回归验证 | 本次目标即放弃 Node 24 支持（TA-3），不验证旧版本 |
| `docs/requests/**` 历史工件仍写 Node 24 | 历史记录，不追改 |

## 6. self-healing 评估

| 项 | 结果 |
|----|------|
| 迭代次数 | 1（无回流） |
| 未闭环 blocker | 0 |
| self-healing loop compliance | **pass** |

## 7. 结论

**AC-1..AC-7 全部 pass。** 可进入 review。
